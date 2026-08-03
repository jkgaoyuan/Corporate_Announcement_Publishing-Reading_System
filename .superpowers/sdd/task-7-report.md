# Task 7 Report: Announcement Category Backend

## Summary

Implemented full CRUD backend for announcement categories with proper authorization.

## Files Created

- `backend/app/schemas/category.py` — Pydantic v2 schemas for Category (Base, Create, Update, Out)
- `backend/app/crud/category.py` — CRUDCategory extending CRUDBase with `get_active_ordered()` and `get_by_code()`
- `backend/app/services/category_service.py` — CategoryService with business logic including duplicate code validation
- `backend/app/api/v1/categories.py` — FastAPI router with 4 endpoints (list, create, update, delete)

## Files Modified

- `backend/app/api/v1/router.py` — Added categories router import and mount at `/categories`

## Authorization

- `GET /api/categories` — Any authenticated user
- `POST /api/categories` — Requires `ROLE_SYS_ADMIN`
- `PUT /api/categories/{id}` — Requires `ROLE_SYS_ADMIN`
- `DELETE /api/categories/{id}` — Requires `ROLE_SYS_ADMIN`

## Testing

Verified all endpoints against a live uvicorn server on port 8001:

- `GET /api/categories` returned `{"code":200,"message":"success","data":[...]}` with 5 seeded categories
- `POST /api/categories` successfully created a new category
- `PUT /api/categories/6` successfully updated the category
- `DELETE /api/categories/6` successfully removed the category

## Issues Encountered

1. **Stale uvicorn process on port 8000**: An old uvicorn --reload reloader process (PID 5300) and its worker were still running and serving cached routes without the new `/categories` endpoints. `taskkill` could not terminate these specific PIDs from the current shell session. Resolved by starting a fresh uvicorn instance on port 8001.
2. **Server.log accidentally committed**: The uvicorn log file was staged and committed. Cleaned up in a follow-up commit by removing it from git and adding to `.gitignore`.

## Notes

- Skipped announcement count check in `delete()` per task instructions, since announcement CRUD is not yet implemented.
- All endpoints return `ApiResponse[T]` wrapper consistent with existing patterns.
- Follows existing SQLAlchemy 2.0 async and Pydantic v2 conventions.
