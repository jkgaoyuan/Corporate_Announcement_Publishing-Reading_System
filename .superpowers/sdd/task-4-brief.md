# Task 4: RBAC Foundation (User / Role / Department)

**Goal:** Implement RBAC foundation endpoints: current user profile, role list, department tree. Build upon Task 3's JWT auth and CRUD base.

**Files:**
- Create: `backend/app/crud/department.py`
- Create: `backend/app/schemas/department.py`
- Create: `backend/app/services/user_service.py`
- Create: `backend/app/api/v1/users.py`
- Create: `backend/app/api/v1/roles.py`
- Create: `backend/app/api/v1/departments.py`
- Modify: `backend/app/api/v1/router.py`

**Interfaces:**
- Consumes: `user_crud`, `role_crud`, `department_crud` (from Task 3)
- Produces: `GET /api/users/me`, `GET /api/roles`, `GET /api/departments/tree`

**Key Implementation Details:**

1. `schemas/department.py`: `DepartmentBase`, `DepartmentCreate`, `DepartmentOut` with `children: List["DepartmentOut"]` for tree structure.

2. `crud/department.py`: `CRUDDepartment` extending `CRUDBase`, adds `get_active_ordered()` to fetch departments ordered by path.

3. `services/user_service.py`: Simple service with `get_current_user_profile()` — can be a thin wrapper or just helper functions.

4. `api/v1/users.py`: `GET /me` endpoint returning `ApiResponse[UserOut]`, protected by `get_current_user` dependency.

5. `api/v1/roles.py`: `GET /` endpoint returning `ApiResponse[List[RoleOut]]`, protected by `get_current_user`.

6. `api/v1/departments.py`: `GET /tree` endpoint that:
   - Fetches all active departments ordered by path
   - Builds a tree structure in Python (parent-child mapping)
   - Returns `ApiResponse[List[DepartmentOut]]`
   - Protected by `get_current_user`

7. `api/v1/router.py`: Mount `users`, `roles`, `departments` routers with appropriate prefixes.

**Verification:**
1. Start server: `cd backend && uvicorn app.main:app --reload --port 8000`
2. Login to get token:
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```
3. Test endpoints:
```bash
curl http://localhost:8000/api/users/me -H "Authorization: Bearer <token>"
curl http://localhost:8000/api/roles -H "Authorization: Bearer <token>"
curl http://localhost:8000/api/departments/tree -H "Authorization: Bearer <token>"
```
Expected: All return `{"code":200,"message":"success","data":...}`

**Commit:** `git add backend/ && git commit -m "feat: RBAC foundation with user profile, role list, department tree"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 4 section.
