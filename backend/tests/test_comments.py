import pytest
from tests.conftest import create_user, auth_headers, create_category, create_announcement_payload


@pytest.mark.asyncio
async def test_create_comment_success_200(client, db, seeded_roles):
    # API-COM-001
    user = await create_user(db, "commenter", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "comment_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="评论", code="COMMENT")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("comment_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    r = await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("commenter"),
        json={"content": "Great announcement!"},
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["content"] == "Great announcement!"
    assert data["user_id"] == user.id


@pytest.mark.asyncio
async def test_list_comments_success_200(client, db, seeded_roles):
    # API-COM-002
    user = await create_user(db, "comment_lister", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "comment_lister_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="评论2", code="COMMENT2")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("comment_lister_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("comment_lister"),
        json={"content": "First comment"},
    )

    r = await client.get(f"/api/announcements/{ann_id}/comments", headers=auth_headers("comment_lister"))
    assert r.status_code == 200
    items = r.json()["data"]
    assert len(items) == 1
    assert items[0]["content"] == "First comment"


@pytest.mark.asyncio
async def test_create_comment_disabled_400(client, db, seeded_roles):
    # API-COM-003
    user = await create_user(db, "comment_disabled", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "comment_disabled_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="评论关", code="COMMENT_OFF")
    payload = await create_announcement_payload(category.id, overrides={"is_comment_enabled": False})
    ann_r = await client.post("/api/announcements", headers=auth_headers("comment_disabled_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    r = await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("comment_disabled"),
        json={"content": "Should fail"},
    )
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_create_comment_without_auth_401(client, db, seeded_roles):
    # API-COM-004
    r = await client.post("/api/announcements/1/comments", json={"content": "test"})
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_delete_comment_success_200(client, db, seeded_roles):
    # API-COM-005
    user = await create_user(db, "comment_deleter", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "comment_deleter_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="评论删", code="COMMENT_DEL")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("comment_deleter_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    com_r = await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("comment_deleter"),
        json={"content": "To be deleted"},
    )
    com_id = com_r.json()["data"]["id"]

    r = await client.delete(f"/api/comments/{com_id}", headers=auth_headers("comment_deleter"))
    assert r.status_code == 200
    assert r.json()["data"]["deleted"] is True


@pytest.mark.asyncio
async def test_delete_comment_by_other_403(client, db, seeded_roles):
    # API-COM-006
    user1 = await create_user(db, "comment_owner", "secret123", role_codes=["ROLE_EMPLOYEE"])
    user2 = await create_user(db, "comment_other", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "comment_perm_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="评论权限", code="COMMENT_PERM")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("comment_perm_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    com_r = await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("comment_owner"),
        json={"content": "Mine"},
    )
    com_id = com_r.json()["data"]["id"]

    r = await client.delete(f"/api/comments/{com_id}", headers=auth_headers("comment_other"))
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_like_comment_success_200(client, db, seeded_roles):
    # API-COM-LIKE-001
    user = await create_user(db, "comment_liker", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "comment_liker_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="点赞", code="LIKE")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("comment_liker_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    com_r = await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("comment_liker"),
        json={"content": "Like me"},
    )
    com_id = com_r.json()["data"]["id"]

    r = await client.post(f"/api/comments/{com_id}/like", headers=auth_headers("comment_liker"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["liked"] is True


@pytest.mark.asyncio
async def test_unlike_comment_success_200(client, db, seeded_roles):
    # API-COM-LIKE-002
    user = await create_user(db, "comment_unliker", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "comment_unliker_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="取消点赞", code="UNLIKE")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("comment_unliker_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    com_r = await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("comment_unliker"),
        json={"content": "Unlike me"},
    )
    com_id = com_r.json()["data"]["id"]

    await client.post(f"/api/comments/{com_id}/like", headers=auth_headers("comment_unliker"))
    r = await client.delete(f"/api/comments/{com_id}/like", headers=auth_headers("comment_unliker"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["liked"] is False


@pytest.mark.asyncio
async def test_like_comment_list_returns_like_count(client, db, seeded_roles):
    # API-COM-LIKE-003
    user = await create_user(db, "like_counter", "secret123", role_codes=["ROLE_EMPLOYEE"])
    admin = await create_user(db, "like_counter_admin", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="点赞计数", code="LIKE_COUNT")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("like_counter_admin"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    com_r = await client.post(
        f"/api/announcements/{ann_id}/comments",
        headers=auth_headers("like_counter"),
        json={"content": "Count me"},
    )
    com_id = com_r.json()["data"]["id"]

    await client.post(f"/api/comments/{com_id}/like", headers=auth_headers("like_counter"))

    r = await client.get(f"/api/announcements/{ann_id}/comments", headers=auth_headers("like_counter"))
    assert r.status_code == 200
    items = r.json()["data"]
    assert len(items) == 1
    assert items[0]["like_count"] == 1
    assert items[0]["is_liked"] is True
