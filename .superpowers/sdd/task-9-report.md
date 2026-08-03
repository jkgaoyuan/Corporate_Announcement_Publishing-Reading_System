# Task 9 Report: Announcement Publish Backend

## Summary

Implemented the complete announcement publish backend with CRUD operations, scope-based read record creation, and REST API endpoints.

## Files Created

- `backend/app/schemas/announcement.py` — Pydantic schemas for Announcement (Base, Create, Update, Out, ListOut)
- `backend/app/schemas/read_record.py` — Pydantic schemas for ReadRecord (Base, Create, Update, Out)
- `backend/app/crud/announcement.py` — CRUDAnnouncement with `get_published` (using `func.count()`) and `get_by_category`
- `backend/app/crud/read_record.py` — CRUDReadRecord with `get_by_announcement_and_user` and `create_for_user`
- `backend/app/services/announcement_service.py` — AnnouncementService handling creation with scope push, published list, and detail with view count increment
- `backend/app/api/v1/announcements.py` — FastAPI router with POST /, GET /, GET /{id} endpoints

## Files Modified

- `backend/app/api/v1/router.py` — Added announcements router import and mount at `/announcements`

## Key Implementation Details

1. **Scope-based read record push**: When creating an announcement with `scope_type=ALL`, read records are created for all active users. When `scope_type=DEPARTMENT` with `department_ids`, read records are created only for users in those departments.
2. **Transaction safety**: `create_for_user` does not commit individually; the service flushes the announcement, adds all read records to the session, then commits once. This ensures atomicity.
3. **View count increment**: The detail endpoint (`GET /{id}`) increments `view_count` and commits the change.
4. **ApiResponse wrapper**: All endpoints return `ApiResponse[T]` as per project convention.
5. **Role-based access**: Creation requires `ROLE_DEPT_ADMIN` or `ROLE_SYS_ADMIN`; list and detail require any authenticated user.

## Verification

- `python -c "from app.main import app"` imported cleanly with no errors.
- Started server on port 9000 and tested all endpoints:
  - **POST /api/announcements** — Created announcements successfully (ALL scope and DEPARTMENT scope)
  - **GET /api/announcements** — Listed published announcements with pagination metadata
  - **GET /api/announcements/1** — Retrieved detail with incremented view count
- Read records were correctly created in the `read_record` table for both announcements.
- No existing functionality was broken.

## Issues Encountered

- **Minor**: The spec's `create_for_user` snippet included `await db.commit()`, which would conflict with the service-level transaction control. Resolved by removing the commit from `create_for_user` so the service can commit atomically after all read records are created.
- **Minor**: Port 8000 was already in use by a previous server instance. Testing was done on port 9000 instead.

## Commit

`254e21d` feat: announcement publish backend with scope push and read records
