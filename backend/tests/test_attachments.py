import os
import tempfile
import pytest
from httpx import AsyncClient

from tests.conftest import create_user, auth_headers, create_category, create_announcement_payload


@pytest.fixture
def temp_upload_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        old_dir = None
        try:
            from app.core.config import settings
            old_dir = settings.UPLOAD_DIR
            settings.UPLOAD_DIR = tmpdir
            yield tmpdir
        finally:
            if old_dir is not None:
                settings.UPLOAD_DIR = old_dir


@pytest.mark.asyncio
async def test_upload_attachment_success_200(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-001
    user = await create_user(db, "att_uploader", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="附件", code="ATT")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("att_uploader"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    files = {"file": ("test.txt", b"Hello attachment", "text/plain")}
    r = await client.post(
        f"/api/announcements/{ann_id}/attachments",
        headers=auth_headers("att_uploader"),
        files=files,
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["original_filename"] == "test.txt"
    assert data["file_size"] == 16
    assert data["mime_type"] == "text/plain"


@pytest.mark.asyncio
async def test_list_attachments_success_200(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-002
    user = await create_user(db, "att_lister", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="附件2", code="ATT2")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("att_lister"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    files = {"file": ("doc.txt", b"doc content", "text/plain")}
    await client.post(
        f"/api/announcements/{ann_id}/attachments",
        headers=auth_headers("att_lister"),
        files=files,
    )

    r = await client.get(f"/api/announcements/{ann_id}/attachments", headers=auth_headers("att_lister"))
    assert r.status_code == 200
    items = r.json()["data"]
    assert len(items) == 1
    assert items[0]["original_filename"] == "doc.txt"


@pytest.mark.asyncio
async def test_download_attachment_success_200(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-003
    user = await create_user(db, "att_downloader", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="附件3", code="ATT3")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("att_downloader"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    files = {"file": ("data.csv", b"a,b,c\n1,2,3", "text/csv")}
    up_r = await client.post(
        f"/api/announcements/{ann_id}/attachments",
        headers=auth_headers("att_downloader"),
        files=files,
    )
    att_id = up_r.json()["data"]["id"]

    r = await client.get(f"/api/attachments/{att_id}/download", headers=auth_headers("att_downloader"))
    assert r.status_code == 200
    assert r.content == b"a,b,c\n1,2,3"
    assert r.headers.get("content-disposition", "").find("data.csv") != -1


@pytest.mark.asyncio
async def test_delete_attachment_success_200(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-004
    user = await create_user(db, "att_deleter", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    category = await create_category(db, name="附件4", code="ATT4")
    payload = await create_announcement_payload(category.id)
    ann_r = await client.post("/api/announcements", headers=auth_headers("att_deleter"), json=payload)
    ann_id = ann_r.json()["data"]["id"]

    files = {"file": ("tmp.txt", b"tmp", "text/plain")}
    up_r = await client.post(
        f"/api/announcements/{ann_id}/attachments",
        headers=auth_headers("att_deleter"),
        files=files,
    )
    att_id = up_r.json()["data"]["id"]

    r = await client.delete(f"/api/attachments/{att_id}", headers=auth_headers("att_deleter"))
    assert r.status_code == 200
    assert r.json()["data"]["deleted"] is True

    # Verify list is empty
    list_r = await client.get(f"/api/announcements/{ann_id}/attachments", headers=auth_headers("att_deleter"))
    assert len(list_r.json()["data"]) == 0


@pytest.mark.asyncio
async def test_upload_attachment_without_auth_401(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-005
    files = {"file": ("x.txt", b"x", "text/plain")}
    r = await client.post("/api/announcements/1/attachments", files=files)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_upload_attachment_without_permission_403(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-006
    user = await create_user(db, "att_employee", "secret123", role_codes=["ROLE_EMPLOYEE"])
    files = {"file": ("x.txt", b"x", "text/plain")}
    r = await client.post("/api/announcements/1/attachments", headers=auth_headers("att_employee"), files=files)
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_upload_to_nonexistent_announcement_404(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-007
    user = await create_user(db, "att_404", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
    files = {"file": ("x.txt", b"x", "text/plain")}
    r = await client.post(
        "/api/announcements/99999/attachments",
        headers=auth_headers("att_404"),
        files=files,
    )
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_upload_oversized_file_400(client, db, seeded_roles, temp_upload_dir):
    # API-ATT-008
    from app.core.config import settings
    old_max = settings.MAX_UPLOAD_SIZE
    settings.MAX_UPLOAD_SIZE = 5  # 5 bytes limit
    try:
        user = await create_user(db, "att_big", "secret123", role_codes=["ROLE_DEPT_ADMIN"])
        category = await create_category(db, name="附件大", code="ATT_BIG")
        payload = await create_announcement_payload(category.id)
        ann_r = await client.post("/api/announcements", headers=auth_headers("att_big"), json=payload)
        ann_id = ann_r.json()["data"]["id"]

        files = {"file": ("big.txt", b"1234567890", "text/plain")}
        r = await client.post(
            f"/api/announcements/{ann_id}/attachments",
            headers=auth_headers("att_big"),
            files=files,
        )
        assert r.status_code == 400
        assert "too large" in r.json()["message"].lower() or "large" in r.json()["message"].lower()
    finally:
        settings.MAX_UPLOAD_SIZE = old_max
