# Task 13: End-to-End Integration Test (M1 Closure)

**Goal:** Verify complete M1 flow: Login → Create Category → Publish Announcement → View List → View Detail → Read Record Updated.

**Test Checklist:**

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Backend import check | `python -c "from app.main import app"` passes |
| 2 | Frontend build check | `vite build` passes |
| 3 | Login API test | POST /api/auth/login returns token |
| 4 | Category list API test | GET /api/categories returns 5 seeded categories |
| 5 | Announcement creation API test | POST /api/announcements creates announcement + read records |
| 6 | Announcement list API test | GET /api/announcements returns paginated list |
| 7 | Read record API test | POST /api/read-records/{id}/read marks as READ |

**Steps:**

1. Run backend import check
2. Run frontend build check
3. If backend server can start, run API smoke tests with curl
4. Fix any discovered integration issues
5. Commit M1 closure

**Commit:** `git add . && git commit -m "feat: M1 core chain complete - auth, category, announcement CRUD, read record"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 13 section.
