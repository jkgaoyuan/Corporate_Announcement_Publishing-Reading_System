# Task 3: JWT Authentication (Login / Refresh / Logout)

**Goal:** Implement JWT-based authentication with bcrypt password hashing, login/refresh/logout endpoints, and OAuth2PasswordBearer integration.

**Files:**
- Create: `backend/app/schemas/common.py` (ApiResponse wrapper)
- Create: `backend/app/schemas/auth.py` (LoginRequest, LoginResponse, TokenPayload)
- Create: `backend/app/schemas/user.py`
- Create: `backend/app/schemas/role.py`
- Create: `backend/app/crud/__init__.py`
- Create: `backend/app/crud/base.py` (CRUDBase generic class)
- Create: `backend/app/crud/user.py` (CRUDUser with get_by_username, create with bcrypt)
- Create: `backend/app/crud/role.py` (CRUDRole with get_by_code)
- Create: `backend/app/services/auth_service.py`
- Modify: `backend/app/core/security.py` (ensure all JWT/bcrypt/OAuth2 utilities are present)
- Modify: `backend/app/api/v1/auth.py` (login endpoint)
- Modify: `backend/app/api/v1/router.py` (ensure auth router mounted)
- Modify: `backend/app/main.py` (add HTTPException handler for 401/403)

**Interfaces:**
- Consumes: `user_crud.get_by_username()`, `role_crud.get_by_code()`, `security.verify_password`, `security.create_access_token`
- Produces: `POST /api/auth/login` → `ApiResponse[LoginResponse]`, `POST /api/auth/refresh`, `POST /api/auth/logout`

**Key Implementation Details:**

1. `schemas/common.py`: `ApiResponse[T]` generic wrapper with `success()` and `error()` classmethods.

2. `schemas/auth.py`: `LoginRequest` (username, password with Field validators), `LoginResponse` (token, token_type, expires_in), `TokenPayload` (sub).

3. `crud/base.py`: Generic `CRUDBase[ModelType, CreateSchemaType, UpdateSchemaType]` with async `get`, `get_multi`, `create`, `update`, `remove`.

4. `crud/user.py`: Extends CRUDBase, adds `get_by_username()`, overrides `create()` to hash password with bcrypt.

5. `crud/role.py`: Extends CRUDBase, adds `get_by_code()`.

6. `services/auth_service.py`: 
   - `authenticate(db, username, password)` → queries user, verifies bcrypt password, returns user or None.
   - `login(db, login_request)` → authenticate, create JWT token, return LoginResponse.

7. `api/v1/auth.py`:
   - `POST /login` → takes LoginRequest, calls auth_service.login(), returns ApiResponse[LoginResponse].
   - On invalid credentials: raise HTTPException 401.

**Verification:**
1. Start server: `cd backend && uvicorn app.main:app --reload --port 8000`
2. Test login with seed admin user:
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```
Expected: `{"code":200,"message":"success","data":{"token":"...","token_type":"Bearer","expires_in":86400}}`

**Commit:** `git add backend/ && git commit -m "feat: JWT authentication with login, ApiResponse wrapper, CRUD base"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 3 section.
