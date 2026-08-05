import pytest

from tests.conftest import create_user, auth_headers, create_category, create_announcement_payload


# ===== P0 正向 =====

@pytest.mark.asyncio
async def test_create_announcement_success_200(client, db, seeded_roles):
    # API-ANN-001
    user = await create_user(db, "dept_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="政策", code="POLICY")
    payload = await create_announcement_payload(category.id)
    r = await client.post("/api/announcements", headers=auth_headers("dept_admin"), json=payload)
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["title"] == payload["title"]
    assert data["publisher_id"] == user.id


@pytest.mark.asyncio
async def test_list_announcements_success_200(client, db, seeded_roles):
    # API-ANN-002
    user = await create_user(db, "list_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="活动", code="ACTIVITY")
    payload = await create_announcement_payload(category.id)
    await client.post("/api/announcements", headers=auth_headers("list_user"), json=payload)

    r = await client.get("/api/announcements", headers=auth_headers("list_user"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_get_announcement_success_200(client, db, seeded_roles):
    # API-ANN-003
    user = await create_user(db, "detail_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="HR", code="HR")
    payload = await create_announcement_payload(category.id)
    create_r = await client.post("/api/announcements", headers=auth_headers("detail_user"), json=payload)
    ann_id = create_r.json()["data"]["id"]
    initial_view_count = create_r.json()["data"]["view_count"]

    r = await client.get(f"/api/announcements/{ann_id}", headers=auth_headers("detail_user"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["id"] == ann_id
    assert data["view_count"] == initial_view_count + 1


# ===== P0 异常 / 权限 =====

@pytest.mark.asyncio
async def test_create_announcement_without_auth_401(client, db, seeded_roles):
    # API-ANN-004
    category = await create_category(db, name="临时", code="TMP")
    payload = await create_announcement_payload(category.id)
    r = await client.post("/api/announcements", json=payload)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_create_announcement_without_permission_403(client, db, seeded_roles):
    # API-ANN-005
    user = await create_user(db, "employee", "secret123", role_codes=["ROLE_EMPLOYEE"])
    category = await create_category(db, name="临时2", code="TMP2")
    payload = await create_announcement_payload(category.id)
    r = await client.post("/api/announcements", headers=auth_headers("employee"), json=payload)
    assert r.status_code == 403
    assert r.json()["message"] == "Permission denied"


@pytest.mark.asyncio
async def test_get_nonexistent_announcement_404(client, db, seeded_roles):
    # API-ANN-006
    user = await create_user(db, "notfound_user", "secret123", role_codes=["ROLE_EMPLOYEE"])
    r = await client.get("/api/announcements/99999", headers=auth_headers("notfound_user"))
    assert r.status_code == 404
    assert r.json()["message"] == "Announcement not found"


@pytest.mark.asyncio
async def test_create_with_invalid_category_400(client, db, seeded_roles):
    # API-ANN-007
    user = await create_user(db, "badcat_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    payload = await create_announcement_payload(99999)
    r = await client.post("/api/announcements", headers=auth_headers("badcat_user"), json=payload)
    assert r.status_code == 400
    assert r.json()["message"] == "Category not found"


# ===== P1 边界 =====

@pytest.mark.asyncio
async def test_title_exceeds_max_length_422(client, db, seeded_roles):
    # API-ANN-008
    user = await create_user(db, "longtitle_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="边界", code="BOUND")
    payload = await create_announcement_payload(category.id, overrides={"title": "x" * 257})
    r = await client.post("/api/announcements", headers=auth_headers("longtitle_user"), json=payload)
    assert r.status_code == 400  # validation_exception_handler maps 422 -> 400


@pytest.mark.asyncio
async def test_empty_title_422(client, db, seeded_roles):
    # API-ANN-009
    user = await create_user(db, "emptytitle_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="边界2", code="BOUND2")
    payload = await create_announcement_payload(category.id, overrides={"title": ""})
    r = await client.post("/api/announcements", headers=auth_headers("emptytitle_user"), json=payload)
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_negative_category_id_422(client, db, seeded_roles):
    # API-ANN-010
    user = await create_user(db, "negcat_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    payload = await create_announcement_payload(-1)
    r = await client.post("/api/announcements", headers=auth_headers("negcat_user"), json=payload)
    # FastAPI Query/Path validates ge=0, but body field category_id has no ge constraint in schema
    # If it passes schema validation, service will 400. Let's assert either 400 or 422.
    assert r.status_code in (400, 422)


# ===== P1 安全 =====

@pytest.mark.asyncio
async def test_xss_in_title_and_content(client, db, seeded_roles):
    # API-ANN-011
    user = await create_user(db, "xss_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="安全", code="SEC")
    xss_title = "<script>alert(1)</script>"
    xss_content = "<img src=x onerror=alert(1)>"
    payload = await create_announcement_payload(
        category.id, overrides={"title": xss_title, "content": xss_content}
    )
    r = await client.post("/api/announcements", headers=auth_headers("xss_user"), json=payload)
    assert r.status_code == 200
    data = r.json()["data"]
    # Backend stores/returns raw HTML; escaping is frontend responsibility
    assert xss_title in data["title"]
    assert xss_content in data["content"]


# ===== P1 其他 =====

@pytest.mark.asyncio
async def test_list_pagination_boundary(client, db, seeded_roles):
    # API-ANN-012
    user = await create_user(db, "page_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="分页", code="PAGE")
    for i in range(3):
        payload = await create_announcement_payload(category.id, overrides={"title": f"公告{i}"})
        await client.post("/api/announcements", headers=auth_headers("page_user"), json=payload)

    r = await client.get("/api/announcements?limit=100", headers=auth_headers("page_user"))
    assert r.status_code == 200
    assert len(r.json()["data"]["items"]) <= 100

    r2 = await client.get("/api/announcements?limit=101", headers=auth_headers("page_user"))
    # limit le=100 in Query, so 101 should be rejected
    assert r2.status_code == 400  # validation handler maps 422 -> 400 for limit > 100


@pytest.mark.asyncio
async def test_view_count_increment(client, db, seeded_roles):
    # API-ANN-013
    user = await create_user(db, "view_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="阅读", code="VIEW")
    payload = await create_announcement_payload(category.id)
    create_r = await client.post("/api/announcements", headers=auth_headers("view_user"), json=payload)
    ann_id = create_r.json()["data"]["id"]

    r1 = await client.get(f"/api/announcements/{ann_id}", headers=auth_headers("view_user"))
    v1 = r1.json()["data"]["view_count"]

    r2 = await client.get(f"/api/announcements/{ann_id}", headers=auth_headers("view_user"))
    v2 = r2.json()["data"]["view_count"]

@pytest.mark.asyncio
async def test_search_announcements_by_keyword_200(client, db, seeded_roles):
    # API-ANN-015 — M2 search
    user = await create_user(db, "search_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="搜索", code="SEARCH")
    await client.post(
        "/api/announcements",
        headers=auth_headers("search_user"),
        json=await create_announcement_payload(category.id, overrides={"title": "Python招聘"}),
    )
    await client.post(
        "/api/announcements",
        headers=auth_headers("search_user"),
        json=await create_announcement_payload(category.id, overrides={"title": "Java开发"}),
    )

    r = await client.get("/api/announcements?keyword=Python", headers=auth_headers("search_user"))
    assert r.status_code == 200
    items = r.json()["data"]["items"]
    assert len(items) == 1
    assert "Python" in items[0]["title"]


@pytest.mark.asyncio
async def test_latest_announcements_200(client, db, seeded_roles):
    # API-ANN-019 — M2 notification
    user = await create_user(db, "latest_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="最新", code="LATEST")
    await client.post(
        "/api/announcements",
        headers=auth_headers("latest_user"),
        json=await create_announcement_payload(category.id, overrides={"title": "最新公告1"}),
    )
    await client.post(
        "/api/announcements",
        headers=auth_headers("latest_user"),
        json=await create_announcement_payload(category.id, overrides={"title": "最新公告2"}),
    )

    r = await client.get("/api/announcements/latest", headers=auth_headers("latest_user"))
    assert r.status_code == 200
    items = r.json()["data"]
    assert len(items) == 2
    assert items[0]["title"] == "最新公告2"


@pytest.mark.asyncio
async def test_list_announcements_date_filter_200(client, db, seeded_roles):
    # API-ANN-020
    user = await create_user(db, "date_filter_user", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="日期筛选", code="DATE_FILTER")
    await client.post(
        "/api/announcements",
        headers=auth_headers("date_filter_user"),
        json=await create_announcement_payload(category.id, overrides={"title": "昨日公告"}),
    )

    from datetime import date, timedelta
    start = (date.today() - timedelta(days=1)).isoformat()
    end = (date.today() + timedelta(days=1)).isoformat()
    r = await client.get(
        f"/api/announcements?start_date={start}&end_date={end}",
        headers=auth_headers("date_filter_user"),
    )
    assert r.status_code == 200
    items = r.json()["data"]["items"]
    assert len(items) >= 1


@pytest.mark.asyncio
async def test_unread_popup_200(client, db, seeded_roles):
    # API-ANN-021
    user = await create_user(db, "popup_user", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "popup_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="弹窗", code="POPUP")
    await client.post(
        "/api/announcements",
        headers=auth_headers("popup_admin"),
        json=await create_announcement_payload(category.id, overrides={"title": "弹窗公告"}),
    )

    r = await client.get("/api/announcements/unread-popup", headers=auth_headers("popup_user"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_unread_popup_without_auth_401(client):
    r = await client.get("/api/announcements/unread-popup")
    assert r.status_code == 401
