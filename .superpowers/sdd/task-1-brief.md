# Task 1: Backend Project Scaffold (Python FastAPI)

**Goal:** Set up the Python FastAPI backend project with all required dependencies and core configuration files.

**Files to Create:**
- `backend/requirements.txt`
- `backend/.env`
- `backend/app/__init__.py`
- `backend/app/main.py`
- `backend/app/core/__init__.py`
- `backend/app/core/config.py`
- `backend/app/core/db.py`
- `backend/app/core/security.py`
- `backend/app/api/__init__.py`
- `backend/app/api/v1/__init__.py`
- `backend/app/api/v1/router.py`
- `backend/app/api/v1/auth.py` (placeholder)
- `backend/alembic.ini`

**Dependencies:** See `backend/requirements.txt` in the plan for exact versions (fastapi, uvicorn, sqlalchemy[asyncio], alembic, asyncpg, python-jose, passlib, pydantic, pydantic-settings, python-multipart, pytest, pytest-asyncio, httpx).

**Key Implementation Details:**

`config.py`: Pydantic Settings with `.env` file support, CORS origins validator.

`db.py`: SQLAlchemy 2.0 async engine + AsyncSession + DeclarativeBase + `get_db()` dependency.

`security.py`: bcrypt via passlib, JWT encode/decode via python-jose, OAuth2PasswordBearer scheme.

`main.py`: FastAPI app instance, CORS middleware, global exception handlers (ValueError → 400, generic → 500), router mount at `/api`.

`router.py`: APIRouter aggregate, currently mounts auth router at `/auth`.

`auth.py`: Placeholder login endpoint returning `{"msg": "ok"}`.

**Verification:**
1. `cd backend && pip install -r requirements.txt`
2. `uvicorn app.main:app --reload --port 8000`
3. Expected: Server starts, Swagger UI available at `http://localhost:8000/docs`
4. `curl http://localhost:8000/docs` returns HTML (OpenAPI docs page)

**Commit:** `git add backend/ && git commit -m "feat: backend project scaffold with FastAPI, SQLAlchemy async, Alembic, JWT"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 1 section.
