import pytest

from tests.conftest import create_user, auth_headers, create_category, create_announcement_payload


@pytest.mark.asyncio
async def test_full_lifecycle_e2e(client, db, seeded_roles):
    # E2E-001: 创建公告 → 列表出现 → 详情查看 → 标记已读
    admin = await create_user(db, "e2e_admin", "secret123", role_codes=["ROLE_SYS_ADMIN"])
    publisher = await create_user(db, "e2e_pub", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    reader = await create_user(db, "e2e_reader", "secret123", role_codes=["ROLE_EMPLOYEE"])

    # 1. SYS_ADMIN creates a category
    cat_r = await client.post(
        "/api/categories",
        headers=auth_headers("e2e_admin"),
        json={"name": "E2E分类", "code": "E2E_CAT", "sort_order": 1},
    )
    assert cat_r.status_code == 200
    category_id = cat_r.json()["data"]["id"]

    # 2. DEPT_ADMIN publishes an announcement scoped to ALL
    payload = await create_announcement_payload(
        category_id,
        overrides={"title": "E2E公告", "scope_type": "ALL"},
    )
    ann_r = await client.post("/api/announcements", headers=auth_headers("e2e_pub"), json=payload)
    assert ann_r.status_code == 200
    ann_id = ann_r.json()["data"]["id"]
    assert ann_r.json()["data"]["publisher_id"] == publisher.id

    # 3. Employee sees the announcement in the list
    list_r = await client.get("/api/announcements", headers=auth_headers("e2e_reader"))
    assert list_r.status_code == 200
    items = list_r.json()["data"]["items"]
    ann_ids = [item["id"] for item in items]
    assert ann_id in ann_ids

    # 4. Employee views the announcement detail
    detail_r = await client.get(f"/api/announcements/{ann_id}", headers=auth_headers("e2e_reader"))
    assert detail_r.status_code == 200
    assert detail_r.json()["data"]["title"] == "E2E公告"
    view_count_after_detail = detail_r.json()["data"]["view_count"]

    # 5. Employee marks it as read
    read_r = await client.post(f"/api/read-records/{ann_id}/read", headers=auth_headers("e2e_reader"))
    assert read_r.status_code == 200
    assert read_r.json()["data"]["read_status"] == "READ"

    # 6. Re-fetch detail; view_count should have incremented once more if we fetch again
    detail_r2 = await client.get(f"/api/announcements/{ann_id}", headers=auth_headers("e2e_reader"))
    assert detail_r2.json()["data"]["view_count"] == view_count_after_detail + 1
