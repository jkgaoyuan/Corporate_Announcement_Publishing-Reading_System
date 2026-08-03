# Task 3 Review Report

## Summary
- Overall assessment: NEEDS_FIX
- Number of issues: 2 Critical, 4 Important, 3 Minor

## Issues

### [Critical] Issue 1: Timing attack vulnerability in login endpoint
- **File**: `backend/app/services/auth_service.py`
- **Line**: 11-18
- **Description**: When the username does not exist, the function raises `HTTPException` immediately without performing bcrypt password verification. When the username exists but the password is wrong, it performs a bcrypt `verify_password` call (~50-100ms) before raising. An attacker can measure response times to enumerate valid usernames, which is a significant reconnaissance risk in a corporate system.
- **Fix**: Extract an `authenticate()` method. When `user` is `None`, perform a dummy `verify_password` call (e.g., against a dummy hash) before returning `None`, ensuring both failure paths execute bcrypt work.

### [Critical] Issue 2: SECRET_KEY rotates on every application restart
- **File**: `backend/app/core/config.py`
- **Line**: 11
- **Description**: `SECRET_KEY: str = secrets.token_urlsafe(32)` generates a new random key every time the module is imported (i.e., on every app restart or process spawn). This invalidates all existing JWT tokens on every deployment, auto-scale event, or worker restart, breaking user sessions in production.
- **Fix**: Change the default to a stable string (e.g., `"change-me-in-production"`) or raise an error if the environment variable is missing. Stable secret keys must come from environment variables.

### [Important] Issue 3: Missing `authenticate()` function in auth_service
- **File**: `backend/app/services/auth_service.py`
- **Description**: The brief explicitly requires `authenticate(db, username, password)` as a standalone function/method that queries the user, verifies the bcrypt password, and returns the user or `None`. The current implementation inlines all authentication logic inside `login()`, violating the spec and making the code harder to test and reuse.
- **Fix**: Add `async def authenticate(self, db, username, password) -> Optional[User]` (or a standalone function) and have `login()` call it.

### [Important] Issue 4: Missing refresh and logout endpoints
- **File**: `backend/app/api/v1/auth.py`
- **Description**: The brief requires "login/refresh/logout endpoints". Only `POST /login` is implemented. Refresh and logout endpoints are completely missing.
- **Fix**: Add `POST /refresh` (validate current token, issue new token) and `POST /logout` (client-side token discard or blocklist if implemented) endpoints.

### [Important] Issue 5: Disabled/banned users can still log in and use tokens
- **File**: `backend/app/services/auth_service.py` (line 11-23) and `backend/app/api/deps.py` (line 12-25)
- **Description**: Neither `auth_service.login()` nor `deps.get_current_user()` checks `user.status == 1` (active). A user with `status = 0` (disabled) can still obtain a new token and access protected endpoints with an existing token.
- **Fix**: In `authenticate()` / `login()`, reject users with `status != 1`. In `get_current_user()`, raise `credentials_exception` if `user.status != 1`.

### [Important] Issue 6: `CRUDUser.create` silently drops `avatar_url`
- **File**: `backend/app/crud/user.py`
- **Line**: 17-30
- **Description**: `UserCreate` (via `UserBase`) includes `avatar_url`, but the overridden `create()` method does not pass `avatar_url` to the `User(...)` constructor. This causes the field to be silently discarded, resulting in data loss.
- **Fix**: Pass `avatar_url=obj_in.avatar_url` in the `User(...)` constructor, or revert to using `self.model(**obj_in.model_dump())` while overriding only the password field.

### [Minor] Issue 7: `TokenPayload` schema is unused
- **File**: `backend/app/schemas/auth.py`
- **Description**: `TokenPayload` is defined per the brief, but `backend/app/core/security.py` defines its own `TokenData` model and `decode_access_token` returns `TokenData`. `TokenPayload` is never imported or used anywhere, creating a ghost schema that will diverge from the actual implementation.
- **Fix**: Replace `TokenData` in `security.py` with `TokenPayload` (or vice versa) and use a single token payload schema consistently.

### [Minor] Issue 8: Missing `__init__.py` in new packages
- **File**: `backend/app/schemas/` and `backend/app/services/`
- **Description**: Both directories lack `__init__.py`. While Python 3.3+ supports implicit namespace packages, some tooling, linters, and packaging workflows still expect explicit package markers.
- **Fix**: Add empty `__init__.py` files to both directories.

### [Minor] Issue 9: Unused import in `deps.py`
- **File**: `backend/app/api/deps.py`
- **Line**: 1
- **Description**: `from typing import Optional` is imported but never used in the file.
- **Fix**: Remove the unused import.

## Positive Findings
- SQLAlchemy 2.0 patterns are correctly used throughout (`select()`, `Mapped`, `mapped_column`, `AsyncSession`, `expire_on_commit=False`).
- Pydantic v2 compatibility is solid: `model_dump()`, `ConfigDict(from_attributes=True)`, and `Field(...)` validators are all correctly applied.
- Password hashing uses `passlib[bcrypt]` via `CryptContext` with the `bcrypt` scheme; the seed migration also hashes the admin password with bcrypt.
- `OAuth2PasswordBearer` `tokenUrl` correctly matches the mounted router path (`/api/auth/login`).
- Global exception handlers in `main.py` successfully unify 401/403 responses into the `ApiResponse` format.
- All database operations are properly awaited, and the `get_db` dependency yields async sessions correctly.
- The `user_role` association table and bidirectional `relationship` definitions in `User` and `Role` models are correctly configured.

## Verdict
NEEDS_FIX with 2 critical and 4 important issues
