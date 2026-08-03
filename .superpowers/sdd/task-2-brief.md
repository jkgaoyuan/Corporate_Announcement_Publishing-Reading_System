# Task 2: Database Schema (Alembic Migration)

**Goal:** Create SQLAlchemy 2.0 async models and generate/run Alembic migration for all core tables.

**Files:**
- Modify: `backend/alembic/env.py` (add async support, import Base and models)
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/user.py`
- Create: `backend/app/models/role.py`
- Create: `backend/app/models/department.py`
- Create: `backend/app/models/category.py`
- Create: `backend/app/models/announcement.py`
- Create: `backend/app/models/read_record.py`
- Create: `backend/alembic/versions/xxxx_init_schema.py` (auto-generated)

**Interfaces:**
- Consumes: `app.core.db.Base`, `app.core.config.settings`
- Produces: 6 tables (user, role, department, announcement_category, announcement, read_record) + user_role association table

**Key Implementation Details:**

1. Update `alembic/env.py` for async: use `async_engine_from_config`, `run_sync(do_run_migrations)`, import `Base` and all models.

2. Models to create (SQLAlchemy 2.0 style with `Mapped`, `mapped_column`):
   - `User`: id, username (unique), password, real_name, email, phone, avatar_url, department_id (FK), status, created_at, updated_at. Many-to-many with Role via `user_role` table.
   - `Role`: id, name, code (unique), description, status.
   - `Department`: id, name, code (unique), parent_id (self-FK), path, status.
   - `Category` (announcement_category): id, name, code (unique), sort_order, status.
   - `Announcement`: id, title, content (Text), summary, cover_image, category_id (FK), publisher_id (FK), priority, status, scope_type, effective_date, expiry_date, is_comment_enabled, view_count, created_at, updated_at.
   - `ReadRecord`: id, announcement_id (FK), user_id (FK), read_status, read_time, created_at. UniqueConstraint on (announcement_id, user_id).

3. Generate migration: `cd backend && alembic revision --autogenerate -m "init schema"`

4. Add seed data to migration `upgrade()`:
   - 3 roles: ROLE_EMPLOYEE, ROLE_DEPT_ADMIN, ROLE_SYS_ADMIN
   - 1 root department
   - 5 categories: 制度/活动/人事/行政/紧急

5. Run migration: `cd backend && alembic upgrade head`

**Verification:**
- Connect to PostgreSQL and run `\dt` — expect 7 tables
- Query seed data: `SELECT * FROM role;` — 3 rows

**Commit:** `git add backend/ && git commit -m "feat: database schema with Alembic migration and seed data"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 2 section.
