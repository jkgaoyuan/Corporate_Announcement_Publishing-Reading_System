import pytest
from datetime import datetime, timezone

from app.models.announcement import Announcement
from app.models.category import Category
from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User
from tests.conftest import create_user, auth_headers


@pytest.mark.asyncio
async def test_export_read_statistics_success(client, db, seeded_roles):
    """API-EXP-001: 导出公告阅读统计 Excel"""
    dept = Department(name="技术部", code="TECH", status=1)
    db.add(dept)
    await db.flush()

    admin = await create_user(db, "exp_admin", role_codes=["ROLE_SYS_ADMIN"], department_id=dept.id)
    user1 = await create_user(db, "exp_user1", role_codes=["ROLE_EMPLOYEE"], department_id=dept.id)

    category = Category(name="测试分类", code="EXP", status=1)
    db.add(category)
    await db.flush()

    ann = Announcement(
        title="导出测试公告", content="内容", category_id=category.id,
        publisher_id=admin.id, status="PUBLISHED", scope_type="ALL",
    )
    db.add(ann)
    await db.flush()

    rr = ReadRecord(
        announcement_id=ann.id, user_id=user1.id,
        read_status="READ", read_time=datetime.now(timezone.utc),
    )
    db.add(rr)
    await db.commit()

    r = await client.get(
        f"/api/exports/read-statistics?announcementId={ann.id}",
        headers=auth_headers("exp_admin"),
    )
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert len(r.content) > 0


@pytest.mark.asyncio
async def test_export_read_statistics_unauthorized(client):
    """API-EXP-002: 未认证导出返回 401"""
    r = await client.get("/api/exports/read-statistics?announcementId=1")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_export_read_statistics_forbidden(client, db, seeded_roles):
    """API-EXP-003: 普通员工导出返回 403"""
    await create_user(db, "exp_employee", role_codes=["ROLE_EMPLOYEE"])
    r = await client.get("/api/exports/read-statistics?announcementId=1", headers=auth_headers("exp_employee"))
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_export_read_statistics_csv_success(client, db, seeded_roles):
    """API-EXP-004: 导出公告阅读统计 CSV"""
    dept = Department(name="研发部", code="RD", status=1)
    db.add(dept)
    await db.flush()

    admin = await create_user(db, "csv_admin", role_codes=["ROLE_SYS_ADMIN"], department_id=dept.id)
    user1 = await create_user(db, "csv_user1", role_codes=["ROLE_EMPLOYEE"], department_id=dept.id)

    category = Category(name="CSV分类", code="CSV", status=1)
    db.add(category)
    await db.flush()

    ann = Announcement(
        title="CSV测试公告", content="内容", category_id=category.id,
        publisher_id=admin.id, status="PUBLISHED", scope_type="ALL",
    )
    db.add(ann)
    await db.flush()

    rr = ReadRecord(
        announcement_id=ann.id, user_id=user1.id,
        read_status="READ", read_time=datetime.now(timezone.utc),
    )
    db.add(rr)
    await db.commit()

    r = await client.get(
        f"/api/exports/read-statistics/csv?announcementId={ann.id}",
        headers=auth_headers("csv_admin"),
    )
    assert r.status_code == 200
    assert "text/csv" in r.headers["content-type"]
    assert len(r.content) > 0
    assert b"\xef\xbb\xbf" in r.content  # UTF-8 BOM
