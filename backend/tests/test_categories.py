import pytest

from tests.conftest import create_user, auth_headers, create_category


# ===== P0 正向 =====

@pytest.mark.asyncio
async def test_list_categories_success_200(client, db, seeded_roles):
    # API-CAT-001
    user = await create_user(db, "cat_lister", "secret123", role_codes=["ROLE_EMPLOYEE"])
    await create_category(db, name="分类A", code="CAT_A")
    await create_category(db, name="分类B", code="CAT_B")

    r = await client.get("/api/categories", headers=auth_headers("cat_lister"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert len(data) >= 2


@pytest.mark.asyncio
async def test_create_category_success_200(client, db, seeded_roles):
    # API-CAT-002
    user = await create_user(db, "cat_admin", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    r = await client.post(
        "/api/categories",
        headers=auth_headers("cat_admin"),
        json={"name": "新分类", "code": "NEW_CAT", "sort_order": 1},
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["name"] == "新分类"
    assert data["code"] == "NEW_CAT"


@pytest.mark.asyncio
async def test_update_category_success_200(client, db, seeded_roles):
    # API-CAT-003
    user = await create_user(db, "cat_updater", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    category = await create_category(db, name="旧名称", code="OLD_CAT")
    r = await client.put(
        f"/api/categories/{category.id}",
        headers=auth_headers("cat_updater"),
        json={"name": "新名称", "sort_order": 99},
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["name"] == "新名称"
    assert data["sort_order"] == 99


@pytest.mark.asyncio
async def test_delete_category_success_200(client, db, seeded_roles):
    # API-CAT-004
    user = await create_user(db, "cat_deleter", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    category = await create_category(db, name="待删", code="DEL_CAT")
    r = await client.delete(f"/api/categories/{category.id}", headers=auth_headers("cat_deleter"))
    assert r.status_code == 200


# ===== P0 异常 / 权限 =====

@pytest.mark.asyncio
async def test_create_category_without_auth_401(client):
    # API-CAT-005
    r = await client.post("/api/categories", json={"name": "x", "code": "X"})
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_create_category_without_permission_403(client, db, seeded_roles):
    # API-CAT-006
    user = await create_user(db, "cat_employee", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    r = await client.post(
        "/api/categories",
        headers=auth_headers("cat_employee"),
        json={"name": "x", "code": "X"},
    )
    assert r.status_code == 403
    assert r.json()["message"] == "Permission denied"


@pytest.mark.asyncio
async def test_update_nonexistent_category_404(client, db, seeded_roles):
    # API-CAT-007
    user = await create_user(db, "cat_upd_404", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    r = await client.put(
        "/api/categories/99999",
        headers=auth_headers("cat_upd_404"),
        json={"name": "x"},
    )
    assert r.status_code == 404
    assert r.json()["message"] == "Category not found"


@pytest.mark.asyncio
async def test_delete_nonexistent_category_404(client, db, seeded_roles):
    # API-CAT-008
    user = await create_user(db, "cat_del_404", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    r = await client.delete("/api/categories/99999", headers=auth_headers("cat_del_404"))
    assert r.status_code == 404
    assert r.json()["message"] == "Category not found"


# ===== P1 边界 =====

@pytest.mark.asyncio
async def test_create_duplicate_code_400(client, db, seeded_roles):
    # API-CAT-009
    user = await create_user(db, "cat_dup", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    await create_category(db, name="已有", code="DUP_CODE")
    r = await client.post(
        "/api/categories",
        headers=auth_headers("cat_dup"),
        json={"name": "重复", "code": "DUP_CODE"},
    )
    assert r.status_code == 400
    assert "already exists" in r.json()["message"]


@pytest.mark.asyncio
async def test_update_to_duplicate_code_400(client, db, seeded_roles):
    # API-CAT-010
    user = await create_user(db, "cat_dup2", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    c1 = await create_category(db, name="分类1", code="CODE_1")
    c2 = await create_category(db, name="分类2", code="CODE_2")
    r = await client.put(
        f"/api/categories/{c2.id}",
        headers=auth_headers("cat_dup2"),
        json={"code": "CODE_1"},
    )
    assert r.status_code == 400
    assert "already exists" in r.json()["message"]


@pytest.mark.asyncio
async def test_code_exceeds_max_length_422(client, db, seeded_roles):
    # API-CAT-011
    user = await create_user(db, "cat_long", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    r = await client.post(
        "/api/categories",
        headers=auth_headers("cat_long"),
        json={"name": "x", "code": "x" * 65},
    )
    assert r.status_code == 400  # validation handler maps 422 -> 400


# ===== P1 安全 =====

@pytest.mark.asyncio
async def test_xss_in_category_name(client, db, seeded_roles):
    # API-CAT-012
    user = await create_user(db, "cat_xss", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    xss_name = "<script>alert(1)</script>"
    r = await client.post(
        "/api/categories",
        headers=auth_headers("cat_xss"),
        json={"name": xss_name, "code": "XSS_CAT"},
    )
    assert r.status_code == 200
    assert xss_name in r.json()["data"]["name"]
