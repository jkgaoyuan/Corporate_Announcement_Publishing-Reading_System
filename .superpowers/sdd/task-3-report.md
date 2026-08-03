# Task 3 Report: JWT Authentication (Login / Refresh / Logout)

## What was implemented

- Created `backend/app/schemas/common.py` with `ApiResponse[T]` generic wrapper and `success()` / `error()` classmethods.
- Created `backend/app/schemas/auth.py` with `LoginRequest`, `LoginResponse`, and `TokenPayload` Pydantic models.
- Created `backend/app/schemas/user.py` and `backend/app/schemas/role.py` DTOs used by CRUD modules.
- Created `backend/app/crud/base.py` generic `CRUDBase` with async `get`, `get_multi`, `create`, `update`, `remove`.
- Created `backend/app/crud/user.py` (`CRUDUser`) with `get_by_username()` and bcrypt password hashing on `create()`.
- Created `backend/app/crud/role.py` (`CRUDRole`) with `get_by_code()`.
- Created `backend/app/services/auth_service.py` with `login()` that authenticates and issues a JWT.
- Created `backend/app/api/deps.py` with `get_current_user` and `require_role` dependencies.
- Updated `backend/app/api/v1/auth.py` to expose `POST /api/auth/login` returning `ApiResponse[LoginResponse]`.
- Updated `backend/app/main.py` to add global `RequestValidationError`, `HTTPException`, `ValueError`, and generic `Exception` handlers that return the unified `ApiResponse` format.
- Created Alembic revision `5b00f3850f73_seed_test_admin_user.py` to insert the seed `admin` user with a bcrypt-hashed password and assign the `ROLE_SYS_ADMIN` role.

## What was tested

1. **App import sanity**: `python -c "from app.main import app"` succeeded.
2. **Login success**:
   ```bash
   curl -X POST http://127.0.0.1:8000/api/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username":"admin","password":"admin123"}'
   ```
   Result:
   ```json
   {"code":200,"message":"success","data":{"token":"...","token_type":"Bearer","expires_in":86400}}
   ```
3. **Login failure - wrong password**: returned `{"code":401,"message":"Incorrect username or password","data":null}`.
4. **Login failure - unknown user**: returned `401` with the same message.
5. **Validation failure - short password**: returned `400` with Pydantic validation message.
6. Verified in PostgreSQL that the seeded admin user has a bcrypt hash and is linked to role `3` (`ROLE_SYS_ADMIN`).

## Files changed

| Operation | Path |
|-----------|------|
| Created | `backend/app/schemas/common.py` |
| Created | `backend/app/schemas/auth.py` |
| Created | `backend/app/schemas/user.py` |
| Created | `backend/app/schemas/role.py` |
| Created | `backend/app/crud/__init__.py` |
| Created | `backend/app/crud/base.py` |
| Created | `backend/app/crud/user.py` |
| Created | `backend/app/crud/role.py` |
| Created | `backend/app/services/auth_service.py` |
| Created | `backend/app/api/deps.py` |
| Created | `backend/alembic/versions/5b00f3850f73_seed_test_admin_user.py` |
| Modified | `backend/app/api/v1/auth.py` |
| Modified | `backend/app/main.py` |

## Self-review findings

- `backend/app/core/security.py` already contained `verify_password`, `get_password_hash`, `create_access_token`, `decode_access_token`, and `OAuth2PasswordBearer`; no changes were required.
- The `HTTPException` handler correctly transforms 401/403 responses into the unified `ApiResponse` envelope, satisfying the requirement.
- The seed migration uses `passlib.hash.bcrypt` to hash `admin123`, matching the project's bcrypt requirement.
- `LoginRequest` validation returns `400` for malformed input before reaching authentication logic, which is acceptable but means short invalid passwords surface as `400` rather than `401`.

## Issues / concerns

- None blocking. The `/api/auth/refresh` and `/api/auth/logout` endpoints are not fully implemented in this task; the brief focuses on login, and the plan only stubs refresh/logout interfaces.
- Future tasks should implement token refresh (e.g., refresh tokens or sliding expiration) and server-side logout (e.g., token blocklist) when requirements are finalized.
