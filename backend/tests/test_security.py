import pytest
from tests.conftest import create_user, auth_headers


# ===== 安全测试：SQL 注入 =====

@pytest.mark.asyncio
async def test_sql_injection_in_keyword_search(client, db, seeded_roles):
    """API-SEC-001: 关键词搜索中的 SQL 注入应被无害化"""
    await create_user(db, "sec_user", role_codes=["ROLE_EMPLOYEE"])

    payload = "' OR 1=1 --"
    r = await client.get(
        f"/api/announcements?keyword={payload}",
        headers=auth_headers("sec_user"),
    )
    # Should not 500; normal results or empty list
    assert r.status_code == 200


@pytest.mark.asyncio
async def test_sql_injection_in_login_username(client):
    """API-SEC-002: 登录用户名 SQL 注入不应导致异常"""
    r = await client.post("/api/auth/login", json={
        "username": "' OR 1=1 --",
        "password": "anything",
    })
    assert r.status_code == 401


# ===== 安全测试：XSS =====

@pytest.mark.asyncio
async def test_xss_in_announcement_title(client, db, seeded_roles):
    """API-SEC-003: 公告标题中的 XSS 脚本存储后应可被正常查询"""
    from app.models.category import Category

    admin = await create_user(db, "xss_admin", role_codes=["ROLE_SYS_ADMIN"])

    category = Category(name="XSS测试", code="XSS", status=1)
    db.add(category)
    await db.flush()

    xss_title = "<script>alert('xss')</script>"
    r = await client.post("/api/announcements", json={
        "title": xss_title,
        "content": "正常内容",
        "category_id": category.id,
    }, headers=auth_headers("xss_admin"))
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["title"] == xss_title  # Backend stores raw; frontend sanitizes


# ===== 性能基线测试 =====

@pytest.mark.asyncio
async def test_announcements_list_response_time(client, db, seeded_roles):
    """API-PERF-001: 公告列表响应时间应小于 500ms"""
    import time

    await create_user(db, "perf_user", role_codes=["ROLE_EMPLOYEE"])

    start = time.time()
    r = await client.get("/api/announcements?page=0&size=10", headers=auth_headers("perf_user"))
    elapsed = (time.time() - start) * 1000

    assert r.status_code == 200
    assert elapsed < 500
