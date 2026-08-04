import pytest

from tests.conftest import create_user, auth_headers


# ===== P0 正向 =====

@pytest.mark.asyncio
async def test_login_success_200(client, db, seeded_roles):
    # API-AUTH-001
    user = await create_user(db, "loginer", "secret123", role_codes=["ROLE_EMPLOYEE"])
    r = await client.post("/api/auth/login", json={"username": "loginer", "password": "secret123"})
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["token"]
    assert data["token_type"] == "Bearer"
    assert data["expires_in"] > 0


@pytest.mark.asyncio
async def test_refresh_token_success_200(client, db, seeded_roles):
    # API-AUTH-005
    user = await create_user(db, "refresher", "secret123", role_codes=["ROLE_EMPLOYEE"])
    headers = auth_headers("refresher")
    r = await client.post("/api/auth/refresh", headers=headers)
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["token"]
    assert data["token_type"] == "Bearer"


# ===== P0 异常 =====

@pytest.mark.asyncio
async def test_login_wrong_password_401(client, db, seeded_roles):
    # API-AUTH-002
    user = await create_user(db, "wrongpass", "secret123", role_codes=["ROLE_EMPLOYEE"])
    r = await client.post("/api/auth/login", json={"username": "wrongpass", "password": "wrong1"})
    assert r.status_code == 401
    assert r.json()["message"] == "Incorrect username or password"


@pytest.mark.asyncio
async def test_login_nonexistent_user_401(client):
    # API-AUTH-003
    r = await client.post("/api/auth/login", json={"username": "nobody", "password": "any123"})
    assert r.status_code == 401
    assert r.json()["message"] == "Incorrect username or password"


@pytest.mark.asyncio
async def test_login_disabled_user_401(client, db, seeded_roles):
    # API-AUTH-004
    user = await create_user(db, "disabled", "secret123", status=0, role_codes=["ROLE_EMPLOYEE"])
    r = await client.post("/api/auth/login", json={"username": "disabled", "password": "secret123"})
    assert r.status_code == 401
    assert r.json()["message"] == "Incorrect username or password"


@pytest.mark.asyncio
async def test_refresh_invalid_token_401(client):
    # API-AUTH-006
    r = await client.post("/api/auth/refresh", headers={"Authorization": "Bearer invalidtoken"})
    assert r.status_code == 401


# ===== P1 安全 =====

@pytest.mark.asyncio
async def test_login_sql_injection_401(client, db, seeded_roles):
    # API-AUTH-007
    r = await client.post(
        "/api/auth/login",
        json={"username": "' OR '1'='1", "password": "' OR '1'='1"},
    )
    assert r.status_code == 401
    assert r.json()["message"] == "Incorrect username or password"


# ===== P1 其他 =====

@pytest.mark.asyncio
async def test_logout_success_200(client):
    # API-AUTH-008
    r = await client.post("/api/auth/logout")
    assert r.status_code == 200
    assert r.json()["code"] == 200
