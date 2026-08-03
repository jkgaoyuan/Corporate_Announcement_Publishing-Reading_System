# Task 4 Report: RBAC Foundation

## Summary

Implemented RBAC foundation endpoints for the Corporate Announcement Publishing & Reading System backend.

## Files Created

- `backend/app/schemas/department.py` — DepartmentBase, DepartmentCreate, DepartmentOut (with self-referential `children` field for tree serialization)
- `backend/app/crud/department.py` — CRUDDepartment with `get_active_ordered()` method
- `backend/app/services/user_service.py` — UserService with `get_current_user_profile()` static method
- `backend/app/api/v1/users.py` — `GET /api/users/me` endpoint for current user profile
- `backend/app/api/v1/roles.py` — `GET /api/roles` endpoint for listing all roles
- `backend/app/api/v1/departments.py` — `GET /api/departments/tree` endpoint returning department hierarchy

## Files Modified

- `backend/app/api/v1/router.py` — Mounted users, roles, and departments routers

## Verification

1. **Import check**: `python -c "from app.main import app"` passed without errors.
2. **Server start**: Uvicorn started successfully on port 8000.
3. **Endpoint tests** (using existing seeded data):
   - `POST /api/auth/login` with `admin/admin123` -> returned valid JWT token
   - `GET /api/users/me` with Bearer token -> returned user profile (`admin`, id=1)
   - `GET /api/roles` with Bearer token -> returned 3 roles (ROLE_EMPLOYEE, ROLE_DEPT_ADMIN, ROLE_SYS_ADMIN)
   - `GET /api/departments/tree` with Bearer token -> returned root department tree with empty children list

## Issues Encountered

- None. All endpoints responded correctly with `ApiResponse[T]` wrapper format.
- The `DepartmentOut` self-referential `children` field works correctly with Pydantic v2 string forward references.

## Commit

`5ccff32` feat: RBAC foundation with user profile, role list, department tree
