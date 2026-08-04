import pytest
from datetime import datetime, timezone, timedelta

from app.models.announcement import Announcement
from app.models.category import Category
from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User
from tests.conftest import create_user, auth_headers


@pytest.mark.asyncio
async def test_statistics_dashboard_success(client, db, seeded_roles):
    """API-STAT-001: SYS_ADMIN 可查看统计看板"""
    # Setup data
    dept = Department(name="技术部", code="TECH", status=1)
    db.add(dept)
    await db.flush()

    admin = await create_user(db, "stat_admin", role_codes=["ROLE_SYS_ADMIN"], department_id=dept.id)
    user1 = await create_user(db, "stat_user1", role_codes=["ROLE_EMPLOYEE"], department_id=dept.id)
    user2 = await create_user(db, "stat_user2", role_codes=["ROLE_EMPLOYEE"], department_id=dept.id)

    category = Category(name="测试分类", code="STAT", status=1)
    db.add(category)
    await db.flush()

    # Create announcements
    ann1 = Announcement(
        title="公告1", content="内容1", category_id=category.id,
        publisher_id=admin.id, status="PUBLISHED", scope_type="ALL",
    )
    ann2 = Announcement(
        title="公告2", content="内容2", category_id=category.id,
        publisher_id=admin.id, status="ARCHIVED", scope_type="ALL",
    )
    db.add_all([ann1, ann2])
    await db.flush()

    # Create read records
    rr1 = ReadRecord(announcement_id=ann1.id, user_id=user1.id, read_status="READ", read_time=datetime.now(timezone.utc))
    rr2 = ReadRecord(announcement_id=ann1.id, user_id=user2.id, read_status="UNREAD")
    db.add_all([rr1, rr2])
    await db.commit()

    r = await client.get("/api/statistics/dashboard", headers=auth_headers("stat_admin"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["total_announcements"] == 2
    assert data["total_readers"] == 1
    assert data["avg_read_rate"] == 50.0
    assert len(data["trend"]) == 30
    assert len(data["department_rates"]) >= 1


@pytest.mark.asyncio
async def test_statistics_dashboard_unauthorized(client):
    """API-STAT-002: 未认证访问统计看板返回 401"""
    r = await client.get("/api/statistics/dashboard")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_statistics_dashboard_forbidden(client, db, seeded_roles):
    """API-STAT-003: 普通员工访问统计看板返回 403"""
    await create_user(db, "stat_employee", role_codes=["ROLE_EMPLOYEE"])
    r = await client.get("/api/statistics/dashboard", headers=auth_headers("stat_employee"))
    assert r.status_code == 403
