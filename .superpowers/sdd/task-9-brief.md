# Task 9: Announcement Publish Backend

**Goal:** Implement announcement CRUD backend with publish, list, detail endpoints and scope-based read record creation.

**Files:**
- Create: `backend/app/schemas/announcement.py`
- Create: `backend/app/schemas/read_record.py`
- Create: `backend/app/crud/announcement.py`
- Create: `backend/app/crud/read_record.py`
- Create: `backend/app/services/announcement_service.py`
- Create: `backend/app/api/v1/announcements.py`
- Modify: `backend/app/api/v1/router.py`

**Key Implementation Details:**

1. `schemas/announcement.py`: AnnouncementBase, AnnouncementCreate, AnnouncementUpdate, AnnouncementOut, AnnouncementListOut with Pydantic v2 validators.

2. `schemas/read_record.py`: ReadRecordBase, ReadRecordCreate, ReadRecordUpdate, ReadRecordOut.

3. `crud/announcement.py`: CRUDAnnouncement extending CRUDBase with `get_published()` (returns items + total count) and `get_by_category()`.

4. `crud/read_record.py`: CRUDReadRecord extending CRUDBase with `get_by_announcement_and_user()` and `create_for_user()`.

5. `services/announcement_service.py`:
   - `create()` — validate category exists, create announcement, then based on scope_type:
     - ALL: create read records for ALL active users
     - DEPARTMENT: create read records for users in specified departments
   - `find_published()` — list published announcements with pagination
   - `get_by_id()` — get announcement detail, increment view_count
   - `_to_out()` and `_to_list_out()` — enrich with category_name and publisher_real_name

6. `api/v1/announcements.py`:
   - `POST /` — create announcement (ROLE_DEPT_ADMIN or ROLE_SYS_ADMIN)
   - `GET /` — list published announcements with pagination (any authenticated user)
   - `GET /{id}` — get announcement detail (any authenticated user)

7. `router.py`: Mount announcements router at `/announcements`.

**Verification:**
1. Start server: `cd backend && uvicorn app.main:app --reload --port 8000`
2. Login to get token
3. Create announcement:
```bash
curl -X POST http://localhost:8000/api/announcements \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{"title":"测试公告","content":"内容","category_id":1,"priority":"NORMAL","scope_type":"ALL"}'
```
4. List announcements: `curl http://localhost:8000/api/announcements -H "Authorization: Bearer <token>"`
5. Get detail: `curl http://localhost:8000/api/announcements/1 -H "Authorization: Bearer <token>"`

**Commit:** `git add backend/ && git commit -m "feat: announcement publish backend with scope push and read records"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 9 section.
