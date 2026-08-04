import pytest
from sqlalchemy import select

from app.models.audit_log import AuditLog
from tests.conftest import create_user, auth_headers


# ===== P0 正向 =====

@pytest.mark.asyncio
async def test_middleware_records_audit_log(client, db, seeded_roles):
    """API-ADT-001: 请求后 middleware 自动记录审计日志"""
    user = await create_user(db, "audit_user", role_codes=["ROLE_EMPLOYEE"])

    r = await client.get("/api/users/me", headers=auth_headers("audit_user"))
    assert r.status_code == 200

    # Verify audit log was written
    result = await db.execute(select(AuditLog).where(AuditLog.user_id == user.id))
    log = result.scalar_one_or_none()
    assert log is not None
    assert log.request_method == "GET"
    assert log.request_url.endswith("/api/users/me")
    assert log.result == "SUCCESS"
    assert log.duration >= 0


@pytest.mark.asyncio
async def test_audit_log_list_admin_200(client, db, seeded_roles):
    """API-ADT-002: SYS_ADMIN 可查询审计日志列表"""
    await create_user(db, "admin_user", role_codes=["ROLE_SYS_ADMIN"])

    # Trigger an audit log entry first
    await client.get("/api/users/me", headers=auth_headers("admin_user"))

    r = await client.get("/api/audit-logs", headers=auth_headers("admin_user"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert "items" in data
    assert "total" in data
    assert data["page"] == 0
    assert data["size"] == 20


# ===== P0 异常 / 权限 =====

@pytest.mark.asyncio
async def test_audit_log_list_unauthenticated_401(client):
    """API-ADT-003: 未认证访问审计日志返回 401"""
    r = await client.get("/api/audit-logs")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_audit_log_list_non_admin_403(client, db, seeded_roles):
    """API-ADT-004: 非 SYS_ADMIN 访问审计日志返回 403"""
    await create_user(db, "dept_admin", role_codes=["ROLE_DEPT_ADMIN"])

    r = await client.get("/api/audit-logs", headers=auth_headers("dept_admin"))
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_audit_log_list_employee_403(client, db, seeded_roles):
    """API-ADT-005: 普通员工访问审计日志返回 403"""
    await create_user(db, "employee", role_codes=["ROLE_EMPLOYEE"])

    r = await client.get("/api/audit-logs", headers=auth_headers("employee"))
    assert r.status_code == 403


# ===== P1 筛选 / 边界 =====

@pytest.mark.asyncio
async def test_audit_log_list_filter_by_module(client, db, seeded_roles):
    """API-ADT-006: 按 module 筛选审计日志"""
    await create_user(db, "admin_user2", role_codes=["ROLE_SYS_ADMIN"])
    headers = auth_headers("admin_user2")

    # Trigger logs for users and categories modules
    await client.get("/api/users/me", headers=headers)
    await client.get("/api/categories", headers=headers)

    r = await client.get("/api/audit-logs?module=users", headers=headers)
    assert r.status_code == 200
    data = r.json()["data"]
    assert all(item["module"] == "users" for item in data["items"])


@pytest.mark.asyncio
async def test_audit_log_list_pagination(client, db, seeded_roles):
    """API-ADT-007: 审计日志分页查询"""
    await create_user(db, "admin_user3", role_codes=["ROLE_SYS_ADMIN"])
    headers = auth_headers("admin_user3")

    # Trigger multiple requests to create logs
    for _ in range(3):
        await client.get("/api/users/me", headers=headers)

    r = await client.get("/api/audit-logs?page=0&size=2", headers=headers)
    assert r.status_code == 200
    data = r.json()["data"]
    assert len(data["items"]) <= 2
    assert data["page"] == 0
    assert data["size"] == 2
    assert data["total"] >= 3


# ===== P1 边界：middleware 异常不影响主请求 =====

@pytest.mark.asyncio
async def test_middleware_exception_does_not_break_request(client, db, seeded_roles):
    """API-ADT-008: middleware 异常不影响主请求返回"""
    # Temporarily break the session factory to simulate DB failure
    original = getattr(client._transport.app.state, "audit_log_session_factory", None)
    client._transport.app.state.audit_log_session_factory = lambda: (_ for _ in ()).throw(Exception("DB down"))

    user = await create_user(db, "resilient_user", role_codes=["ROLE_EMPLOYEE"])
    r = await client.get("/api/users/me", headers=auth_headers("resilient_user"))
    assert r.status_code == 200

    # Restore
    if original:
        client._transport.app.state.audit_log_session_factory = original
