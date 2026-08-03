# Task 2 Report: Database Schema (Alembic Migration)

## What Was Implemented

- Created SQLAlchemy 2.0 async models under `backend/app/models/`:
  - `user.py` — User entity with many-to-many `Role` relationship via `user_role` association table.
  - `role.py` — Role entity.
  - `department.py` — Department entity with self-referential `parent_id`.
  - `category.py` — Announcement category entity (table name `announcement_category`).
  - `announcement.py` — Announcement entity with FKs to category and publisher.
  - `read_record.py` — Read record entity with unique constraint on `(announcement_id, user_id)`.
  - `__init__.py` — Aggregates all models for import.
- Updated `backend/alembic/env.py` for async Alembic:
  - Uses `async_engine_from_config` and `run_sync(do_run_migrations)`.
  - Imports `Base` and all model modules so `target_metadata = Base.metadata` discovers the tables.
  - Sets `sqlalchemy.url` from `settings.DATABASE_URL`.
- Generated Alembic migration `backend/alembic/versions/ae0d13aea6b7_init_schema.py` using `alembic revision --autogenerate`.
- Added seed data to the migration's `upgrade()`:
  - 3 roles: `ROLE_EMPLOYEE`, `ROLE_DEPT_ADMIN`, `ROLE_SYS_ADMIN`.
  - 1 root department (`ROOT`).
  - 5 announcement categories: 制度/活动/人事/行政/紧急.
- Added PostgreSQL sequence resets after bulk inserts to prevent duplicate-key errors on later inserts.
- Started PostgreSQL 15 via Docker and applied the migration with `alembic upgrade head`.

## What Was Tested and Results

- **Migration generation**: `alembic revision --autogenerate` produced a single revision containing `create_table` calls for all 7 core tables plus the `user_role` association table.
- **Migration apply**: `alembic upgrade head` ran without errors.
- **Table verification**: `\dt` in PostgreSQL listed 8 relations:
  - `alembic_version`
  - `announcement`
  - `announcement_category`
  - `department`
  - `read_record`
  - `role`
  - `user`
  - `user_role`
- **Seed data verification**:
  - `SELECT * FROM role;` returned 3 rows.
  - `SELECT * FROM department;` returned 1 root row.
  - `SELECT * FROM announcement_category;` returned 5 rows.
- **Sequence verification**: `pg_sequences` showed `role_id_seq=3`, `department_id_seq=1`, `announcement_category_id_seq=5` after migration.
- **Model import sanity**: `python -c "from app.models import ..."` succeeded.

## Files Changed

| Operation | File |
|-----------|------|
| Modify | `backend/alembic/env.py` |
| Create | `backend/app/models/__init__.py` |
| Create | `backend/app/models/user.py` |
| Create | `backend/app/models/role.py` |
| Create | `backend/app/models/department.py` |
| Create | `backend/app/models/category.py` |
| Create | `backend/app/models/announcement.py` |
| Create | `backend/app/models/read_record.py` |
| Create | `backend/alembic/versions/ae0d13aea6b7_init_schema.py` |

## Self-Review Findings

1. **Sequence reset after explicit seed IDs**: The plan's seed data inserts explicit primary keys. In PostgreSQL this leaves the associated sequences at 1, which would cause duplicate-key violations on subsequent inserts. I added `SELECT setval(...)` calls after the bulk inserts to align sequences with the seeded IDs.
2. **Unused `Enum` import**: `backend/app/models/announcement.py` imports `Enum` from SQLAlchemy but does not use it. I left it in place because the task instructs to use the exact model code from the plan; it is harmless and can be cleaned up in a later lint pass.
3. **Column nullability with defaults**: SQLAlchemy 2.0 generated `nullable=False` for `status`, `sort_order`, etc. This is correct — the defaults are client-side Python defaults, not server defaults, and the columns are declared via `Mapped[int]`.
4. **Docker not initially running**: The local Docker Desktop daemon was stopped when the task started. I started it and then launched the PostgreSQL container successfully.

## Issues or Concerns

- No outstanding blockers. The schema is applied, seed data is present, and sequences are correctly reset.
- Future migrations should continue to be generated with `alembic revision --autogenerate` and reviewed before applying, per project constraints.
