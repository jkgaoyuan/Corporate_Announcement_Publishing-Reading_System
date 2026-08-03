# Task 7: Announcement Category Backend

**Goal:** Implement CRUD backend for announcement categories with proper authorization.

**Files:**
- Create: `backend/app/schemas/category.py`
- Create: `backend/app/crud/category.py`
- Create: `backend/app/services/category_service.py`
- Create: `backend/app/api/v1/categories.py`
- Modify: `backend/app/api/v1/router.py`

**Key Implementation Details:**

1. `schemas/category.py`: CategoryBase, CategoryCreate, CategoryUpdate, CategoryOut with Pydantic v2 validators.

2. `crud/category.py`: CRUDCategory extending CRUDBase with `get_active_ordered()` and `get_by_code()`.

3. `services/category_service.py`: 
   - `find_all_active()` — list active categories ordered by sort_order
   - `create()` — check code uniqueness, create category
   - `update()` — check existence, check code uniqueness (excluding self), update
   - `delete()` — check existence, check if category has announcements (if announcement_crud doesn't have get_by_category yet, skip this check or add a simple query)

4. `api/v1/categories.py`:
   - `GET /` — list active categories (any authenticated user)
   - `POST /` — create category (ROLE_SYS_ADMIN only)
   - `PUT /{id}` — update category (ROLE_SYS_ADMIN only)
   - `DELETE /{id}` — delete category (ROLE_SYS_ADMIN only)

5. `router.py`: Mount categories router at `/categories`.

**Verification:**
1. Start server: `cd backend && uvicorn app.main:app --reload --port 8000`
2. Test with curl:
```bash
curl http://localhost:8000/api/categories -H "Authorization: Bearer <token>"
```
Expected: `{"code":200,"message":"success","data":[...]}` with 5 seeded categories

**Commit:** `git add backend/ && git commit -m "feat: announcement category CRUD backend"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 7 section.
