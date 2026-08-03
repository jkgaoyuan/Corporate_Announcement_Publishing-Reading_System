# 公司公告发布与阅读系统 — M1 核心链路实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建前后端分离的企业公告系统 M1 核心链路：项目脚手架 → 数据库 → JWT 鉴权 → RBAC → 公告分类/发布/列表/详情 → 基础阅读记录。

**Architecture:** 后端 FastAPI 0.110+ + SQLAlchemy 2.0 async + PostgreSQL，前端 Vue 3 + Element Plus + Pinia。RESTful API 统一响应格式。

**Tech Stack:** Python 3.10, FastAPI 0.110, Uvicorn 0.29, SQLAlchemy 2.0, Alembic 1.13, python-jose 3.3, passlib 1.7, Pydantic v2, asyncpg 0.29, pytest 8.0, Vue 3.4, Element Plus 2.5, PostgreSQL 15

## Global Constraints

- Python >= 3.10, Node.js >= 18, PostgreSQL >= 15
- 所有 REST API 统一返回格式 `{ "code": 200, "message": "...", "data": {} }`
- 密码必须使用 bcrypt 加密，禁止明文存储
- 数据库迁移使用 Alembic，禁止手动改表
- 所有 router 端点必须通过 `Depends` 显式声明认证/权限依赖（`get_current_user`、`require_role` 等）
- 接口参数必须使用 Pydantic 模型校验
- 前端 Axios 必须封装统一拦截器（Token、错误处理、Loading）
- 代码提交遵循 Conventional Commits 规范

## M1 File Structure

### Backend (`backend/`)

| File | Responsibility |
|------|---------------|
| `requirements.txt` | Python 依赖：FastAPI, Uvicorn, SQLAlchemy, Alembic, asyncpg, python-jose, passlib, pydantic-settings, pytest-asyncio |
| `.env` | 环境变量：数据库 URL、JWT 密钥、CORS 等 |
| `app/main.py` | FastAPI 应用实例、路由挂载、全局异常处理、CORS |
| `app/core/config.py` | Pydantic Settings 配置类，读取 `.env` |
| `app/core/db.py` | SQLAlchemy 2.0 async engine / session / declarative base |
| `app/core/security.py` | JWT 生成/解析/验证、bcrypt 密码哈希、OAuth2PasswordBearer |
| `app/models/user.py` / `role.py` / `department.py` | SQLAlchemy 用户、角色、部门模型 |
| `app/models/announcement.py` | 公告实体 |
| `app/models/category.py` | 公告分类实体 |
| `app/models/read_record.py` | 阅读记录实体 |
| `app/schemas/common.py` | `ApiResponse[T]` 统一响应包装 |
| `app/schemas/auth.py` | 登录请求/响应 Pydantic 模型 |
| `app/schemas/user.py` / `announcement.py` / `category.py` | 业务 DTO |
| `app/crud/base.py` | 通用 CRUDBase |
| `app/crud/user.py` / `role.py` / `department.py` / `category.py` / `announcement.py` / `read_record.py` | 数据访问层 |
| `app/services/auth_service.py` | 登录/刷新/登出业务 |
| `app/services/user_service.py` | 用户业务 |
| `app/services/announcement_service.py` | 公告业务（发布、列表、详情） |
| `app/services/read_record_service.py` | 阅读记录业务 |
| `app/api/deps.py` | FastAPI dependencies：`get_db`、`get_current_user`、`require_role` |
| `app/api/v1/router.py` | APIRouter 聚合 |
| `app/api/v1/auth.py` | 认证接口 |
| `app/api/v1/users.py` | 用户接口 |
| `app/api/v1/roles.py` | 角色接口 |
| `app/api/v1/departments.py` | 部门接口 |
| `app/api/v1/categories.py` | 分类 CRUD |
| `app/api/v1/announcements.py` | 公告接口 |
| `app/api/v1/read_records.py` | 阅读记录接口 |
| `alembic/env.py` | Alembic 环境脚本 |
| `alembic/versions/` | 迁移脚本目录 |

### Frontend (`frontend/`)

| File | Responsibility |
|------|---------------|
| `package.json` | 依赖：vue, element-plus, pinia, vue-router, axios |
| `vite.config.js` | Vite 配置、代理 |
| `src/main.js` | 应用入口：挂载 Vue、注册 Element Plus、引入路由和 Pinia |
| `src/App.vue` | 根组件、路由视图 |
| `src/api/request.js` | Axios 封装：BaseURL、请求/响应拦截器、Token 注入、统一错误处理 |
| `src/api/auth.js` | 认证 API：登录、刷新 Token |
| `src/api/category.js` | 分类 API |
| `src/api/announcement.js` | 公告 API |
| `src/api/readRecord.js` | 阅读记录 API |
| `src/store/auth.js` | Pinia Auth Store：Token、用户信息、登录/登出 |
| `src/store/announcement.js` | Pinia Announcement Store |
| `src/router/index.js` | 路由配置：登录页、公告列表、公告详情、公告发布、分类管理、路由守卫 |
| `src/views/login/LoginView.vue` | 登录页：表单、校验、调用登录 API |
| `src/views/announcement/AnnouncementListView.vue` | 公告列表：表格、分页、操作按钮 |
| `src/views/announcement/AnnouncementDetailView.vue` | 公告详情：标题、内容、浏览量、自动标记已读 |
| `src/views/announcement/AnnouncementFormView.vue` | 公告发布/编辑表单 |
| `src/views/category/CategoryListView.vue` | 分类管理：表格、表单对话框 |

---

## M1 Tasks

### Task 1: Backend Project Scaffold

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/.env`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/core/__init__.py`
- Create: `backend/app/core/config.py`
- Create: `backend/app/core/db.py`
- Create: `backend/app/core/security.py`
- Create: `backend/alembic.ini`

**Interfaces:**
- Produces: FastAPI application entry point, Python dependencies, dev profile config

- [ ] **Step 1: Create `backend/requirements.txt`**

Dependencies to include:

```text
fastapi==0.110.0
uvicorn[standard]==0.29.0
sqlalchemy[asyncio]==2.0.28
alembic==1.13.1
asyncpg==0.29.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
pydantic==2.6.4
pydantic-settings==2.2.1
python-multipart==0.0.9
pytest==8.1.1
pytest-asyncio==0.23.6
httpx==0.27.0
```

- [ ] **Step 2: Create `backend/.env`**

```env
PROJECT_NAME=Corporate Announcement System
BACKEND_CORS_ORIGINS=["http://localhost:3000"]
DATABASE_URL=postgresql+asyncpg://dev_user:dev_pass@localhost:5432/announcement_db
SECRET_KEY=my-super-secret-key-for-jwt-signing-must-be-at-least-256-bits-long
ACCESS_TOKEN_EXPIRE_MINUTES=1440
FIRST_SUPERUSER=admin
FIRST_SUPERUSER_PASSWORD=admin123
```

- [ ] **Step 3: Create `backend/app/core/config.py`**

```python
import secrets
from typing import List, Optional, Union

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Corporate Announcement System"
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    DATABASE_URL: str = "postgresql+asyncpg://dev_user:dev_pass@localhost:5432/announcement_db"
    FIRST_SUPERUSER: Optional[str] = None
    FIRST_SUPERUSER_PASSWORD: Optional[str] = None

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str):
            if v.startswith("["):
                import json
                return json.loads(v)
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, list):
            return v
        raise ValueError(v)

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
```

- [ ] **Step 4: Create `backend/app/core/db.py`**

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

class Base(DeclarativeBase):
    pass


engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

- [ ] **Step 5: Create `backend/app/core/security.py`**

```python
from datetime import datetime, timedelta, timezone
from typing import Optional, Union

from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


class TokenData(BaseModel):
    sub: Optional[str] = None


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(subject: Union[str, int], expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(sub=username)
    except JWTError:
        raise credentials_exception
    return token_data
```

- [ ] **Step 6: Create `backend/app/main.py`**

```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(title=settings.PROJECT_NAME)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"code": 400, "message": str(exc), "data": None})


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"code": 500, "message": "Internal server error", "data": None})


app.include_router(api_router, prefix="/api")
```

- [ ] **Step 7: Create `backend/app/api/v1/router.py`**

```python
from fastapi import APIRouter

from app.api.v1 import auth

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
```

- [ ] **Step 8: Create `backend/app/api/v1/auth.py` placeholder**

```python
from fastapi import APIRouter

router = APIRouter()

@router.post("/login")
async def login_placeholder():
    return {"msg": "ok"}
```

- [ ] **Step 9: Create empty `__init__.py` files**

Create empty files for each Python package:
- `backend/app/__init__.py`
- `backend/app/core/__init__.py`
- `backend/app/api/__init__.py`
- `backend/app/api/v1/__init__.py`

- [ ] **Step 10: Create `backend/alembic.ini`**

Use `alembic init alembic` after installing dependencies, then update `sqlalchemy.url` to point to `postgresql+asyncpg://dev_user:dev_pass@localhost:5432/announcement_db`.

- [ ] **Step 11: Verify install and run**

Run:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Expected: Uvicorn starts, OpenAPI docs available at `http://localhost:8000/docs`.

- [ ] **Step 12: Commit**

```bash
git add backend/
git commit -m "feat: backend project scaffold with FastAPI, SQLAlchemy async, Alembic, JWT"
```

---

### Task 2: Database Schema (Alembic Migration)

**Files:**
- Create: `backend/alembic/versions/20260803_init_schema.py`
- Modify: `backend/alembic/env.py`

**Interfaces:**
- Produces: Database tables with constraints and indexes for all core entities

- [ ] **Step 1: Update `backend/alembic/env.py` for async**

```python
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

from app.core.config import settings
from app.core.db import Base
from app.models import user, role, department, announcement, category, read_record

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 2: Create models for migration discovery**

`backend/app/models/__init__.py`:

```python
from app.models.user import User
from app.models.role import Role
from app.models.department import Department
from app.models.category import Category
from app.models.announcement import Announcement
from app.models.read_record import ReadRecord
```

`backend/app/models/user.py`:

```python
from datetime import datetime, timezone
from typing import List

from sqlalchemy import String, Integer, DateTime, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

user_role = Table(
    "user_role",
    Base.metadata,
    Column("user_id", ForeignKey("user.id"), primary_key=True),
    Column("role_id", ForeignKey("role.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    real_name: Mapped[str] = mapped_column(String(64), nullable=True)
    email: Mapped[str] = mapped_column(String(128), nullable=True)
    phone: Mapped[str] = mapped_column(String(32), nullable=True)
    avatar_url: Mapped[str] = mapped_column(String(255), nullable=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("department.id"), nullable=True)
    status: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    roles: Mapped[List["Role"]] = relationship(
        "Role", secondary=user_role, back_populates="users", lazy="selectin"
    )
```

`backend/app/models/role.py`:

```python
from typing import List

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class Role(Base):
    __tablename__ = "role"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[int] = mapped_column(Integer, default=1)

    users: Mapped[List["User"]] = relationship(
        "User", secondary="user_role", back_populates="roles"
    )
```

`backend/app/models/department.py`:

```python
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Department(Base):
    __tablename__ = "department"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    parent_id: Mapped[int] = mapped_column(ForeignKey("department.id"), nullable=True)
    path: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[int] = mapped_column(Integer, default=1)
```

`backend/app/models/category.py`:

```python
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Category(Base):
    __tablename__ = "announcement_category"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[int] = mapped_column(Integer, default=1)
```

`backend/app/models/announcement.py`:

```python
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, Integer, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Announcement(Base):
    __tablename__ = "announcement"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(String(512), nullable=True)
    cover_image: Mapped[str] = mapped_column(String(255), nullable=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("announcement_category.id"), nullable=False)
    publisher_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    priority: Mapped[str] = mapped_column(String(16), default="NORMAL")
    status: Mapped[str] = mapped_column(String(16), default="PUBLISHED")
    scope_type: Mapped[str] = mapped_column(String(16), default="ALL")
    effective_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    expiry_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    is_comment_enabled: Mapped[bool] = mapped_column(default=True)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
```

`backend/app/models/read_record.py`:

```python
from datetime import datetime, timezone

from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ReadRecord(Base):
    __tablename__ = "read_record"
    __table_args__ = (
        UniqueConstraint("announcement_id", "user_id", name="uq_read_record_announcement_user"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    announcement_id: Mapped[int] = mapped_column(ForeignKey("announcement.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    read_status: Mapped[str] = mapped_column(String(16), default="UNREAD")
    read_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
```

- [ ] **Step 3: Generate Alembic migration**

Run:
```bash
cd backend
alembic revision --autogenerate -m "init schema"
```

Expected: A new file appears under `alembic/versions/` containing `create_table` calls for all models.

- [ ] **Step 4: Add seed data to the migration**

In the generated migration's `upgrade()` function, after table creation, insert seed data:

```python
from alembic import op
import sqlalchemy as sa

# ... upgrade code ...

roles_table = sa.table(
    "role",
    sa.column("id", sa.Integer),
    sa.column("name", sa.String),
    sa.column("code", sa.String),
    sa.column("description", sa.String),
    sa.column("status", sa.Integer),
)
op.bulk_insert(
    roles_table,
    [
        {"id": 1, "name": "员工", "code": "ROLE_EMPLOYEE", "description": "普通员工", "status": 1},
        {"id": 2, "name": "部门管理员", "code": "ROLE_DEPT_ADMIN", "description": "部门管理员", "status": 1},
        {"id": 3, "name": "系统管理员", "code": "ROLE_SYS_ADMIN", "description": "系统管理员", "status": 1},
    ],
)

departments_table = sa.table(
    "department",
    sa.column("id", sa.Integer),
    sa.column("name", sa.String),
    sa.column("code", sa.String),
    sa.column("parent_id", sa.Integer),
    sa.column("path", sa.String),
    sa.column("status", sa.Integer),
)
op.bulk_insert(
    departments_table,
    [
        {"id": 1, "name": "根部门", "code": "ROOT", "parent_id": None, "path": "1", "status": 1},
    ],
)

categories_table = sa.table(
    "announcement_category",
    sa.column("id", sa.Integer),
    sa.column("name", sa.String),
    sa.column("code", sa.String),
    sa.column("sort_order", sa.Integer),
    sa.column("status", sa.Integer),
)
op.bulk_insert(
    categories_table,
    [
        {"id": 1, "name": "制度", "code": "POLICY", "sort_order": 1, "status": 1},
        {"id": 2, "name": "活动", "code": "ACTIVITY", "sort_order": 2, "status": 1},
        {"id": 3, "name": "人事", "code": "HR", "sort_order": 3, "status": 1},
        {"id": 4, "name": "行政", "code": "ADMIN", "sort_order": 4, "status": 1},
        {"id": 5, "name": "紧急", "code": "URGENT", "sort_order": 5, "status": 1},
    ],
)
```

- [ ] **Step 5: Start PostgreSQL**

Run:
```bash
docker run -d --name announcement-postgres \
  -e POSTGRES_DB=announcement_db \
  -e POSTGRES_USER=dev_user \
  -e POSTGRES_PASSWORD=dev_pass \
  -p 5432:5432 postgres:15
```

- [ ] **Step 6: Run Alembic migration**

Run:
```bash
cd backend
alembic upgrade head
```

Expected: Alembic logs show migration applied successfully.

- [ ] **Step 7: Verify tables**

Run:
```bash
docker exec announcement-postgres psql -U dev_user -d announcement_db -c "\dt"
```

Expected: Tables listed: `alembic_version`, `announcement`, `announcement_category`, `department`, `read_record`, `role`, `user`, `user_role`.

- [ ] **Step 8: Commit**

```bash
git add backend/alembic/
git commit -m "feat: database schema with Alembic migration and seed data"
```

---

### Task 3: JWT Authentication (Login / Refresh / Logout)

**Files:**
- Create: `backend/app/schemas/common.py`
- Create: `backend/app/schemas/auth.py`
- Modify: `backend/app/core/security.py` (create security utilities: bcrypt, JWT, OAuth2 scheme)
- Create: `backend/app/crud/__init__.py`
- Create: `backend/app/crud/base.py`
- Create: `backend/app/crud/user.py`
- Create: `backend/app/crud/role.py`
- Create: `backend/app/services/auth_service.py`
- Modify: `backend/app/api/v1/auth.py`
- Modify: `backend/app/api/v1/router.py`
- Modify: `backend/app/main.py` (add validation/HTTP exception handlers)

**Interfaces:**
- Consumes: `user_crud.get_by_username()`, `role_crud.get_by_code()`
- Produces: `POST /api/auth/login` → `{token, type, expiresIn}`, `POST /api/auth/refresh`, `POST /api/auth/logout`

- [ ] **Step 1: Create `backend/app/schemas/common.py`**

```python
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 200
    message: str = "success"
    data: Optional[T] = None

    @classmethod
    def success(cls, data: Optional[T] = None) -> "ApiResponse[T]":
        return cls(code=200, message="success", data=data)

    @classmethod
    def error(cls, code: int, message: str) -> "ApiResponse[None]":
        return cls(code=code, message=message, data=None)
```

- [ ] **Step 2: Create `backend/app/schemas/auth.py`**

```python
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)


class LoginResponse(BaseModel):
    token: str
    token_type: str = "Bearer"
    expires_in: int


class TokenPayload(BaseModel):
    sub: str
```

- [ ] **Step 3: Create `backend/app/crud/base.py`**

```python
from typing import Generic, TypeVar, Optional, List

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: type[ModelType]):
        self.model = model

    async def get(self, db: AsyncSession, id: int) -> Optional[ModelType]:
        result = await db.execute(select(self.model).where(self.model.id == id))
        return result.scalar_one_or_none()

    async def get_multi(self, db: AsyncSession, *, skip: int = 0, limit: int = 100) -> List[ModelType]:
        result = await db.execute(select(self.model).offset(skip).limit(limit))
        return result.scalars().all()

    async def create(self, db: AsyncSession, *, obj_in: CreateSchemaType) -> ModelType:
        db_obj = self.model(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self, db: AsyncSession, *, db_obj: ModelType, obj_in: UpdateSchemaType
    ) -> ModelType:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field in update_data:
            setattr(db_obj, field, update_data[field])
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def remove(self, db: AsyncSession, *, id: int) -> Optional[ModelType]:
        obj = await self.get(db, id)
        if obj:
            await db.delete(obj)
            await db.commit()
        return obj
```

- [ ] **Step 4: Create `backend/app/crud/user.py`**

```python
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.crud.base import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate


class CRUDUser(CRUDBase[User, UserCreate, UserCreate]):
    async def get_by_username(self, db: AsyncSession, *, username: str) -> Optional[User]:
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        db_obj = User(
            username=obj_in.username,
            password=get_password_hash(obj_in.password),
            real_name=obj_in.real_name,
            email=obj_in.email,
            phone=obj_in.phone,
            department_id=obj_in.department_id,
            status=obj_in.status,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


user_crud = CRUDUser(User)
```

- [ ] **Step 5: Create `backend/app/crud/role.py`**

```python
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.role import Role
from app.schemas.role import RoleCreate


class CRUDRole(CRUDBase[Role, RoleCreate, RoleCreate]):
    async def get_by_code(self, db: AsyncSession, *, code: str) -> Optional[Role]:
        result = await db.execute(select(Role).where(Role.code == code))
        return result.scalar_one_or_none()


role_crud = CRUDRole(Role)
```

- [ ] **Step 6: Create `backend/app/schemas/user.py` and `backend/app/schemas/role.py`**

`backend/app/schemas/user.py`:

```python
from typing import Optional

from pydantic import BaseModel, ConfigDict


class UserBase(BaseModel):
    username: str
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    department_id: Optional[int] = None
    status: int = 1


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
```

`backend/app/schemas/role.py`:

```python
from pydantic import BaseModel, ConfigDict


class RoleBase(BaseModel):
    name: str
    code: str
    description: str = ""
    status: int = 1


class RoleCreate(RoleBase):
    pass


class RoleOut(RoleBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
```

- [ ] **Step 7: Create `backend/app/services/auth_service.py`**

```python
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, verify_password
from app.crud.user import user_crud
from app.schemas.auth import LoginRequest, LoginResponse
from app.core.config import settings


class AuthService:
    async def login(self, db: AsyncSession, request: LoginRequest) -> LoginResponse:
        user = await user_crud.get_by_username(db, username=request.username)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )
        if not verify_password(request.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )
        access_token = create_access_token(subject=user.username)
        return LoginResponse(
            token=access_token,
            token_type="Bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )


auth_service = AuthService()
```

- [ ] **Step 8: Update `backend/app/api/v1/auth.py`**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.auth import LoginRequest, LoginResponse
from app.schemas.common import ApiResponse
from app.services.auth_service import auth_service

router = APIRouter()


@router.post("/login", response_model=ApiResponse[LoginResponse])
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    response = await auth_service.login(db, request)
    return ApiResponse.success(response)
```

- [ ] **Step 9: Update `backend/app/api/deps.py`**

```python
from typing import Optional

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.security import oauth2_scheme, decode_access_token
from app.crud.user import user_crud
from app.models.user import User


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token_data = decode_access_token(token)
    user = await user_crud.get_by_username(db, username=token_data.sub)
    if user is None:
        raise credentials_exception
    return user


def require_role(*role_codes: str):
    def _check_role(current_user: User = Depends(get_current_user)) -> User:
        user_roles = {role.code for role in current_user.roles}
        if not any(role in user_roles for role in role_codes):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )
        return current_user
    return _check_role
```

- [ ] **Step 10: Update `backend/app/main.py` with validation/HTTP exception handlers**

```python
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.schemas.common import ApiResponse

app = FastAPI(title=settings.PROJECT_NAME)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    message = errors[0]["msg"] if errors else "Validation error"
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ApiResponse.error(code=400, message=message).model_dump(),
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiResponse.error(code=exc.status_code, message=exc.detail).model_dump(),
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ApiResponse.error(code=400, message=str(exc)).model_dump(),
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ApiResponse.error(code=500, message="Internal server error").model_dump(),
    )


app.include_router(api_router, prefix="/api")
```

- [ ] **Step 11: Update `backend/app/api/v1/router.py` to mount auth router**

```python
from fastapi import APIRouter

from app.api.v1 import auth

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
```

- [ ] **Step 12: Seed a test user**

Create a new Alembic revision:
```bash
cd backend
alembic revision -m "seed test admin user"
```

Edit the generated file's `upgrade()` function:

```python
from alembic import op
from passlib.hash import bcrypt

hashed_password = bcrypt.hash("admin123")
op.execute(
    """
    INSERT INTO "user" (id, username, password, real_name, department_id, status)
    VALUES (1, 'admin', :password, '系统管理员', 1, 1)
    """,
    {"password": hashed_password},
)
op.execute("INSERT INTO user_role (user_id, role_id) VALUES (1, 3)")
```

Run:
```bash
alembic upgrade head
```

- [ ] **Step 13: Test login endpoint**

Run:
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Test:
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Expected: `{ "code": 200, "message": "success", "data": { "token": "...", "token_type": "Bearer", "expires_in": 86400 } }`

- [ ] **Step 14: Commit**

```bash
git add backend/
git commit -m "feat: JWT authentication with login, ApiResponse wrapper, global exception handler"
```

---

### Task 4: RBAC Foundation (User / Role / Department)

**Files:**
- Create: `backend/app/crud/department.py`
- Create: `backend/app/schemas/department.py`
- Create: `backend/app/services/user_service.py`
- Create: `backend/app/api/v1/users.py`
- Create: `backend/app/api/v1/roles.py`
- Create: `backend/app/api/v1/departments.py`
- Modify: `backend/app/api/v1/router.py`

**Interfaces:**
- Consumes: `user_crud`, `role_crud`, `department_crud`
- Produces: `GET /api/users/me`, `GET /api/roles`, `GET /api/departments/tree`

- [ ] **Step 1: Create `backend/app/schemas/department.py`**

```python
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class DepartmentBase(BaseModel):
    name: str
    code: str
    parent_id: Optional[int] = None
    path: Optional[str] = None
    status: int = 1


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentOut(DepartmentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    children: List["DepartmentOut"] = []
```

- [ ] **Step 2: Create `backend/app/crud/department.py`**

```python
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.department import Department
from app.schemas.department import DepartmentCreate


class CRUDDepartment(CRUDBase[Department, DepartmentCreate, DepartmentCreate]):
    async def get_active_ordered(self, db: AsyncSession) -> List[Department]:
        result = await db.execute(
            select(Department).where(Department.status == 1).order_by(Department.path)
        )
        return result.scalars().all()


department_crud = CRUDDepartment(Department)
```

- [ ] **Step 3: Create `backend/app/services/user_service.py`**

```python
from fastapi import Depends

from app.api.deps import get_current_user
from app.models.user import User


class UserService:
    @staticmethod
    def get_current_user_profile(current_user: User = Depends(get_current_user)) -> User:
        return current_user


user_service = UserService()
```

- [ ] **Step 4: Create `backend/app/api/v1/users.py`**

```python
from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.user import UserOut

router = APIRouter()


@router.get("/me", response_model=ApiResponse[UserOut])
async def get_current_user(current_user: User = Depends(get_current_user)):
    return ApiResponse.success(UserOut.model_validate(current_user))
```

- [ ] **Step 5: Create `backend/app/api/v1/roles.py`**

```python
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.crud.role import role_crud
from app.schemas.common import ApiResponse
from app.schemas.role import RoleOut

router = APIRouter()


@router.get("", response_model=ApiResponse[List[RoleOut]])
async def list_roles(
    db: AsyncSession = Depends(get_db),
):
    roles = await role_crud.get_multi(db)
    return ApiResponse.success([RoleOut.model_validate(role) for role in roles])
```

- [ ] **Step 6: Create `backend/app/api/v1/departments.py`**

```python
from typing import List, Optional, Dict

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.crud.department import department_crud
from app.models.department import Department
from app.schemas.common import ApiResponse
from app.schemas.department import DepartmentOut

router = APIRouter()


def build_department_tree(departments: List[Department]) -> List[DepartmentOut]:
    dept_map: Dict[int, DepartmentOut] = {}
    roots: List[DepartmentOut] = []
    for dept in departments:
        dto = DepartmentOut.model_validate(dept)
        dto.children = []
        dept_map[dept.id] = dto
    for dept in departments:
        dto = dept_map[dept.id]
        if dept.parent_id is None or dept.parent_id not in dept_map:
            roots.append(dto)
        else:
            dept_map[dept.parent_id].children.append(dto)
    return roots


@router.get("/tree", response_model=ApiResponse[List[DepartmentOut]])
async def get_department_tree(
    db: AsyncSession = Depends(get_db),
):
    departments = await department_crud.get_active_ordered(db)
    tree = build_department_tree(departments)
    return ApiResponse.success(tree)
```

- [ ] **Step 7: Update `backend/app/api/v1/router.py`**

```python
from fastapi import APIRouter

from app.api.v1 import auth, users, roles, departments

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
```

- [ ] **Step 8: Test endpoints**

```bash
curl http://localhost:8000/api/users/me -H "Authorization: Bearer <token>"
curl http://localhost:8000/api/roles -H "Authorization: Bearer <token>"
curl http://localhost:8000/api/departments/tree -H "Authorization: Bearer <token>"
```

- [ ] **Step 9: Commit**

```bash
git add backend/
git commit -m "feat: RBAC foundation with user profile, role list, department tree"
```

---

### Task 5: Frontend Project Scaffold

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.js`
- Create: `frontend/src/main.js`
- Create: `frontend/src/App.vue`
- Create: `frontend/index.html`

**Interfaces:**
- Produces: Vue 3 SPA with Element Plus, Pinia, Vue Router, Axios

- [ ] **Step 1: Create `frontend/package.json`**

Dependencies: `vue@^3.4.0`, `vue-router@^4.2.0`, `pinia@^2.1.0`, `element-plus@^2.5.0`, `axios@^1.6.0`.
DevDependencies: `vite@^5.0.0`, `@vitejs/plugin-vue@^5.0.0`.

- [ ] **Step 2: Create `frontend/vite.config.js`**

```javascript
import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
```

- [ ] **Step 3: Create `frontend/index.html`**

Standard HTML template with `<div id="app"></div>` and script `src="/src/main.js"`.

- [ ] **Step 4: Create `frontend/src/main.js`**

```javascript
import { createApp } from 'vue';
import { createPinia } from 'pinia';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css';
import App from './App.vue';
import router from './router';

const app = createApp(App);
app.use(createPinia());
app.use(router);
app.use(ElementPlus);
app.mount('#app');
```

- [ ] **Step 5: Create `frontend/src/App.vue`**

```vue
<template>
  <router-view />
</template>
```

- [ ] **Step 6: Install dependencies and verify**

Run: `cd frontend && npm install`
Run: `npm run dev`
Expected: Vite dev server starts on port 3000, blank page loads.

- [ ] **Step 7: Commit**

```bash
git add frontend/
git commit -m "feat: frontend project scaffold with Vue 3, Element Plus, Pinia, Vite"
```

---

### Task 6: Axios Interceptor + Auth Store + Login Page

**Files:**
- Create: `frontend/src/api/request.js`
- Create: `frontend/src/api/auth.js`
- Create: `frontend/src/store/auth.js`
- Create: `frontend/src/router/index.js`
- Create: `frontend/src/views/login/LoginView.vue`

**Interfaces:**
- Consumes: Backend `POST /api/auth/login`
- Produces: Authenticated Axios instance, Pinia auth store, login form with validation

- [ ] **Step 1: Create `frontend/src/api/request.js`**

```javascript
import axios from 'axios';
import { useAuthStore } from '@/store/auth.js';

const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
});

request.interceptors.request.use((config) => {
  const authStore = useAuthStore();
  if (authStore.token) {
    config.headers.Authorization = `Bearer ${authStore.token}`;
  }
  return config;
});

request.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore();
      authStore.logout();
      window.location.href = '/login';
    }
    return Promise.reject(error.response?.data?.message || '请求失败');
  }
);

export default request;
```

- [ ] **Step 2: Create `frontend/src/api/auth.js`**

```javascript
import request from './request.js';

export const login = (data) => request.post('/auth/login', data);
export const getCurrentUser = () => request.get('/users/me');
```

- [ ] **Step 3: Create `frontend/src/store/auth.js`**

```javascript
import { defineStore } from 'pinia';
import { login as loginApi } from '@/api/auth.js';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: null,
  }),
  actions: {
    async login(credentials) {
      const res = await loginApi(credentials);
      this.token = res.data.token;
      localStorage.setItem('token', this.token);
      return res;
    },
    logout() {
      this.token = '';
      this.user = null;
      localStorage.removeItem('token');
    },
  },
});
```

- [ ] **Step 4: Create `frontend/src/router/index.js`**

```javascript
import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/store/auth.js';
import LoginView from '@/views/login/LoginView.vue';

const routes = [
  { path: '/login', name: 'Login', component: LoginView },
  { path: '/', redirect: '/announcements' },
];

const router = createRouter({ history: createWebHistory(), routes });

router.beforeEach((to) => {
  const authStore = useAuthStore();
  if (to.path !== '/login' && !authStore.token) {
    return '/login';
  }
});

export default router;
```

- [ ] **Step 5: Create `frontend/src/views/login/LoginView.vue`**

Template: `el-form` with `username` and `password` fields, `el-button` submit.
Script: Import `useAuthStore`, `useRouter`. Form ref, rules (required, min:6). On submit: call `authStore.login()`, on success `router.push('/announcements')`.

- [ ] **Step 6: Test login flow**

Open `http://localhost:3000/login`, enter admin/admin123, click login.
Expected: Token saved to localStorage, redirected to `/announcements` (blank page OK for now).

- [ ] **Step 7: Commit**

```bash
git add frontend/src/
git commit -m "feat: login page with Axios interceptor, Pinia auth store, Vue Router guard"
```

---

### Task 7: Announcement Category Backend

**Files:**
- Create: `backend/app/crud/category.py`
- Create: `backend/app/schemas/category.py`
- Create: `backend/app/services/category_service.py`
- Create: `backend/app/api/v1/categories.py`
- Modify: `backend/app/api/v1/router.py`

**Interfaces:**
- Produces: `GET /api/categories`, `POST /api/categories`, `PUT /api/categories/{id}`, `DELETE /api/categories/{id}`

- [ ] **Step 1: Create `backend/app/schemas/category.py`**

```python
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class CategoryBase(BaseModel):
    name: str = Field(..., max_length=128)
    code: str = Field(..., max_length=64)
    sort_order: int = 0
    status: int = 1


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    name: Optional[str] = Field(None, max_length=128)
    code: Optional[str] = Field(None, max_length=64)
    sort_order: Optional[int] = None
    status: Optional[int] = None


class CategoryOut(CategoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
```

- [ ] **Step 2: Create `backend/app/crud/category.py`**

```python
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    async def get_active_ordered(self, db: AsyncSession) -> List[Category]:
        result = await db.execute(
            select(Category).where(Category.status == 1).order_by(Category.sort_order)
        )
        return result.scalars().all()

    async def get_by_code(self, db: AsyncSession, *, code: str) -> Optional[Category]:
        result = await db.execute(select(Category).where(Category.code == code))
        return result.scalar_one_or_none()


category_crud = CRUDCategory(Category)
```

- [ ] **Step 3: Create `backend/app/services/category_service.py`**

```python
from typing import List

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.announcement import announcement_crud
from app.crud.category import category_crud
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate


class CategoryService:
    async def find_all_active(self, db: AsyncSession) -> List[CategoryOut]:
        categories = await category_crud.get_active_ordered(db)
        return [CategoryOut.model_validate(c) for c in categories]

    async def create(self, db: AsyncSession, *, obj_in: CategoryCreate) -> CategoryOut:
        existing = await category_crud.get_by_code(db, code=obj_in.code)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category code already exists",
            )
        category = await category_crud.create(db, obj_in=obj_in)
        return CategoryOut.model_validate(category)

    async def update(self, db: AsyncSession, *, id: int, obj_in: CategoryUpdate) -> CategoryOut:
        category = await category_crud.get(db, id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        if obj_in.code:
            existing = await category_crud.get_by_code(db, code=obj_in.code)
            if existing and existing.id != id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Category code already exists",
                )
        updated = await category_crud.update(db, db_obj=category, obj_in=obj_in)
        return CategoryOut.model_validate(updated)

    async def delete(self, db: AsyncSession, *, id: int) -> None:
        category = await category_crud.get(db, id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        announcements = await announcement_crud.get_by_category(db, category_id=id)
        if announcements:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete category with existing announcements",
            )
        await category_crud.remove(db, id=id)


category_service = CategoryService()
```

- [ ] **Step 4: Create `backend/app/api/v1/categories.py`**

```python
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.schemas.common import ApiResponse
from app.services.category_service import category_service

router = APIRouter()


@router.get("", response_model=ApiResponse[List[CategoryOut]])
async def list_categories(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    categories = await category_service.find_all_active(db)
    return ApiResponse.success(categories)


@router.post("", response_model=ApiResponse[CategoryOut])
async def create_category(
    request: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_SYS_ADMIN")),
):
    category = await category_service.create(db, obj_in=request)
    return ApiResponse.success(category)


@router.put("/{id}", response_model=ApiResponse[CategoryOut])
async def update_category(
    id: int,
    request: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_SYS_ADMIN")),
):
    category = await category_service.update(db, id=id, obj_in=request)
    return ApiResponse.success(category)


@router.delete("/{id}", response_model=ApiResponse[None])
async def delete_category(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_SYS_ADMIN")),
):
    await category_service.delete(db, id=id)
    return ApiResponse.success(None)
```

- [ ] **Step 5: Update `backend/app/api/v1/router.py`**

```python
from fastapi import APIRouter

from app.api.v1 import auth, users, roles, departments, categories

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
api_router.include_router(categories.router, prefix="/categories", tags=["categories"])
```

- [ ] **Step 6: Test category endpoints**

```bash
curl http://localhost:8000/api/categories -H "Authorization: Bearer <token>"
```
Expected: List of 5 categories.

- [ ] **Step 7: Commit**

```bash
git add backend/
git commit -m "feat: announcement category CRUD backend with RBAC"
```

---

### Task 8: Announcement Category Frontend

**Files:**
- Create: `frontend/src/api/category.js`
- Create: `frontend/src/views/category/CategoryListView.vue`

**Interfaces:**
- Consumes: `GET /api/categories`, `POST /api/categories`, `PUT /api/categories/{id}`, `DELETE /api/categories/{id}`
- Produces: Category management page with table and form dialog

- [ ] **Step 1: Create `frontend/src/api/category.js`**

```javascript
import request from './request.js';
export const getCategories = () => request.get('/categories');
export const createCategory = (data) => request.post('/categories', data);
export const updateCategory = (id, data) => request.put(`/categories/${id}`, data);
export const deleteCategory = (id) => request.delete(`/categories/${id}`);
```

- [ ] **Step 2: Create `CategoryListView.vue`**

Template: `el-card` with `el-table` (columns: name, code, sortOrder, actions).
Actions: Edit button (opens `el-dialog` with form), Delete button (confirm with `ElMessageBox`).
Top-right: "新增分类" button.
Form fields: name, code, sortOrder.

Script: `ref` for table data, dialog visible, form model, form rules. On mount: `loadData()`. Methods: `handleAdd`, `handleEdit`, `handleDelete`, `submitForm`.

- [ ] **Step 3: Add route**

In `router/index.js`, add `{ path: '/categories', component: () => import('@/views/category/CategoryListView.vue') }`.

- [ ] **Step 4: Test category management**

Navigate to `/categories`. Add a new category, edit it, delete it.
Expected: Table refreshes after each operation.

- [ ] **Step 5: Commit**

```bash
git add frontend/src/
git commit -m "feat: announcement category management frontend"
```

---

### Task 9: Announcement Publish Backend

**Files:**
- Create: `backend/app/crud/announcement.py`
- Create: `backend/app/schemas/announcement.py`
- Create: `backend/app/services/announcement_service.py`
- Create: `backend/app/api/v1/announcements.py`
- Modify: `backend/app/api/v1/router.py`

**Interfaces:**
- Consumes: `category_crud`, `user_crud`, `read_record_crud`
- Produces: `POST /api/announcements` (create), `GET /api/announcements` (list), `GET /api/announcements/{id}` (detail)

- [ ] **Step 1: Create `backend/app/schemas/announcement.py`**

```python
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, Field


class AnnouncementBase(BaseModel):
    title: str = Field(..., max_length=256)
    content: str
    summary: Optional[str] = Field(None, max_length=512)
    cover_image: Optional[str] = Field(None, max_length=255)
    category_id: int
    priority: str = "NORMAL"
    status: str = "PUBLISHED"
    scope_type: str = "ALL"
    department_ids: Optional[List[int]] = None
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    is_comment_enabled: bool = True


class AnnouncementCreate(AnnouncementBase):
    pass


class AnnouncementUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=256)
    content: Optional[str] = None
    summary: Optional[str] = Field(None, max_length=512)
    cover_image: Optional[str] = Field(None, max_length=255)
    category_id: Optional[int] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    scope_type: Optional[str] = None
    department_ids: Optional[List[int]] = None
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    is_comment_enabled: Optional[bool] = None


class AnnouncementOut(AnnouncementBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    publisher_id: int
    view_count: int
    created_at: datetime
    updated_at: datetime
    category_name: Optional[str] = None
    publisher_real_name: Optional[str] = None


class AnnouncementListOut(BaseModel):
    id: int
    title: str
    summary: Optional[str] = None
    category_id: int
    category_name: Optional[str] = None
    publisher_id: int
    publisher_real_name: Optional[str] = None
    priority: str
    status: str
    view_count: int
    created_at: datetime
```

- [ ] **Step 2: Create `backend/app/crud/announcement.py`**

```python
from typing import List, Optional

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.announcement import Announcement
from app.schemas.announcement import AnnouncementCreate, AnnouncementUpdate


class CRUDAnnouncement(CRUDBase[Announcement, AnnouncementCreate, AnnouncementUpdate]):
    async def get_published(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 10
    ) -> tuple[List[Announcement], int]:
        count_result = await db.execute(
            select(select(Announcement).where(Announcement.status == "PUBLISHED").subquery().columns.id)
        )
        total = len(count_result.all())
        result = await db.execute(
            select(Announcement)
            .where(Announcement.status == "PUBLISHED")
            .order_by(desc(Announcement.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all(), total

    async def get_by_category(
        self, db: AsyncSession, *, category_id: int
    ) -> List[Announcement]:
        result = await db.execute(
            select(Announcement).where(Announcement.category_id == category_id)
        )
        return result.scalars().all()


announcement_crud = CRUDAnnouncement(Announcement)
```

- [ ] **Step 3: Create `backend/app/crud/read_record.py`**

```python
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.read_record import ReadRecord
from app.schemas.read_record import ReadRecordCreate, ReadRecordUpdate


class CRUDReadRecord(CRUDBase[ReadRecord, ReadRecordCreate, ReadRecordUpdate]):
    async def get_by_announcement_and_user(
        self, db: AsyncSession, *, announcement_id: int, user_id: int
    ) -> Optional[ReadRecord]:
        result = await db.execute(
            select(ReadRecord).where(
                ReadRecord.announcement_id == announcement_id,
                ReadRecord.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def create_for_user(
        self, db: AsyncSession, *, announcement_id: int, user_id: int
    ) -> ReadRecord:
        db_obj = ReadRecord(
            announcement_id=announcement_id,
            user_id=user_id,
            read_status="UNREAD",
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


read_record_crud = CRUDReadRecord(ReadRecord)
```

- [ ] **Step 4: Create `backend/app/schemas/read_record.py`**

```python
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ReadRecordBase(BaseModel):
    announcement_id: int
    user_id: int
    read_status: str = "UNREAD"
    read_time: Optional[datetime] = None


class ReadRecordCreate(ReadRecordBase):
    pass


class ReadRecordUpdate(BaseModel):
    read_status: Optional[str] = None
    read_time: Optional[datetime] = None


class ReadRecordOut(ReadRecordBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
```

- [ ] **Step 5: Create `backend/app/services/announcement_service.py`**

```python
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.announcement import announcement_crud
from app.crud.category import category_crud
from app.crud.read_record import read_record_crud
from app.crud.user import user_crud
from app.models.announcement import Announcement
from app.models.user import User
from app.schemas.announcement import AnnouncementCreate, AnnouncementOut, AnnouncementListOut


class AnnouncementService:
    async def create(
        self, db: AsyncSession, *, obj_in: AnnouncementCreate, current_user: User
    ) -> AnnouncementOut:
        category = await category_crud.get(db, id=obj_in.category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category not found",
            )

        db_obj = Announcement(
            title=obj_in.title,
            content=obj_in.content,
            summary=obj_in.summary,
            cover_image=obj_in.cover_image,
            category_id=obj_in.category_id,
            publisher_id=current_user.id,
            priority=obj_in.priority,
            status=obj_in.status,
            scope_type=obj_in.scope_type,
            effective_date=obj_in.effective_date,
            expiry_date=obj_in.expiry_date,
            is_comment_enabled=obj_in.is_comment_enabled,
            view_count=0,
        )
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)

        target_users: List[User] = []
        if obj_in.scope_type == "ALL":
            result = await db.execute(select(User).where(User.status == 1))
            target_users = result.scalars().all()
        elif obj_in.scope_type == "DEPARTMENT" and obj_in.department_ids:
            result = await db.execute(
                select(User).where(
                    User.department_id.in_(obj_in.department_ids),
                    User.status == 1,
                )
            )
            target_users = result.scalars().all()

        for target_user in target_users:
            await read_record_crud.create_for_user(
                db, announcement_id=db_obj.id, user_id=target_user.id
            )

        await db.commit()
        return await self._to_out(db, db_obj)

    async def find_published(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 10
    ) -> tuple[List[AnnouncementListOut], int]:
        announcements, total = await announcement_crud.get_published(db, skip=skip, limit=limit)
        return [await self._to_list_out(db, ann) for ann in announcements], total

    async def get_by_id(self, db: AsyncSession, *, id: int) -> AnnouncementOut:
        announcement = await announcement_crud.get(db, id)
        if not announcement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Announcement not found",
            )
        announcement.view_count += 1
        db.add(announcement)
        await db.commit()
        await db.refresh(announcement)
        return await self._to_out(db, announcement)

    async def _to_out(self, db: AsyncSession, announcement: Announcement) -> AnnouncementOut:
        category = await category_crud.get(db, id=announcement.category_id)
        publisher = await user_crud.get(db, id=announcement.publisher_id)
        data = AnnouncementOut.model_validate(announcement)
        data.category_name = category.name if category else None
        data.publisher_real_name = publisher.real_name if publisher else None
        return data

    async def _to_list_out(
        self, db: AsyncSession, announcement: Announcement
    ) -> AnnouncementListOut:
        category = await category_crud.get(db, id=announcement.category_id)
        publisher = await user_crud.get(db, id=announcement.publisher_id)
        return AnnouncementListOut(
            id=announcement.id,
            title=announcement.title,
            summary=announcement.summary,
            category_id=announcement.category_id,
            category_name=category.name if category else None,
            publisher_id=announcement.publisher_id,
            publisher_real_name=publisher.real_name if publisher else None,
            priority=announcement.priority,
            status=announcement.status,
            view_count=announcement.view_count,
            created_at=announcement.created_at,
        )


announcement_service = AnnouncementService()
```

- [ ] **Step 6: Create `backend/app/api/v1/announcements.py`**

```python
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.announcement import AnnouncementCreate, AnnouncementListOut, AnnouncementOut
from app.schemas.common import ApiResponse
from app.services.announcement_service import announcement_service

router = APIRouter()


@router.post("", response_model=ApiResponse[AnnouncementOut])
async def create_announcement(
    request: AnnouncementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_DEPT_ADMIN", "ROLE_SYS_ADMIN")),
):
    announcement = await announcement_service.create(db, obj_in=request, current_user=current_user)
    return ApiResponse.success(announcement)


@router.get("", response_model=ApiResponse[dict])
async def list_announcements(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcements, total = await announcement_service.find_published(db, skip=skip, limit=limit)
    return ApiResponse.success({
        "items": announcements,
        "total": total,
        "skip": skip,
        "limit": limit,
    })


@router.get("/{id}", response_model=ApiResponse[AnnouncementOut])
async def get_announcement(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcement = await announcement_service.get_by_id(db, id=id)
    return ApiResponse.success(announcement)
```

- [ ] **Step 7: Update `backend/app/api/v1/router.py`**

```python
from fastapi import APIRouter

from app.api.v1 import auth, users, roles, departments, categories, announcements

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
api_router.include_router(categories.router, prefix="/categories", tags=["categories"])
api_router.include_router(announcements.router, prefix="/announcements", tags=["announcements"])
```

- [ ] **Step 8: Test announcement creation**

```bash
curl -X POST http://localhost:8000/api/announcements \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{"title":"测试公告","content":"内容","category_id":1,"priority":"NORMAL","scope_type":"ALL","effective_date":"2026-08-01T00:00:00","expiry_date":"2026-08-31T23:59:59","is_comment_enabled":true}'
```

- [ ] **Step 9: Commit**

```bash
git add backend/
git commit -m "feat: announcement publish backend with scope and read record initialization"
```

---

### Task 10: Announcement List & Detail Backend

**Files:**
- Modify: `backend/app/services/announcement_service.py`
- Modify: `backend/app/api/v1/announcements.py`
- Create: `backend/app/schemas/common.py` pagination helper (optional)

**Interfaces:**
- Produces: Paginated announcement list with publisher name and category name; detail with view count increment

- [ ] **Step 1: Verify list method in `backend/app/services/announcement_service.py`**

Already implemented in Task 9:

```python
async def find_published(
    self, db: AsyncSession, *, skip: int = 0, limit: int = 10
) -> tuple[List[AnnouncementListOut], int]:
    announcements, total = await announcement_crud.get_published(db, skip=skip, limit=limit)
    return [await self._to_list_out(db, ann) for ann in announcements], total
```

- [ ] **Step 2: Verify detail method with view count increment**

Already implemented in Task 9:

```python
async def get_by_id(self, db: AsyncSession, *, id: int) -> AnnouncementOut:
    announcement = await announcement_crud.get(db, id)
    if not announcement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Announcement not found",
        )
    announcement.view_count += 1
    db.add(announcement)
    await db.commit()
    await db.refresh(announcement)
    return await self._to_out(db, announcement)
```

- [ ] **Step 3: Verify `backend/app/api/v1/announcements.py` list and detail endpoints**

Already implemented in Task 9. No further changes required.

- [ ] **Step 4: Test list and detail**

```bash
curl "http://localhost:8000/api/announcements?skip=0&limit=10" -H "Authorization: Bearer <token>"
curl "http://localhost:8000/api/announcements/1" -H "Authorization: Bearer <token>"
```

- [ ] **Step 5: Commit**

```bash
git add backend/
git commit -m "feat: announcement list pagination and detail with view count"
```

---

### Task 11: Announcement Form & List & Detail Frontend

**Files:**
- Create: `frontend/src/api/announcement.js`
- Create: `frontend/src/store/announcement.js`
- Create: `frontend/src/views/announcement/AnnouncementListView.vue`
- Create: `frontend/src/views/announcement/AnnouncementDetailView.vue`
- Create: `frontend/src/views/announcement/AnnouncementFormView.vue`
- Modify: `frontend/src/router/index.js`

**Interfaces:**
- Consumes: `GET /api/announcements`, `GET /api/announcements/{id}`, `POST /api/announcements`
- Produces: Announcement list page, detail page, create form page

- [ ] **Step 1: Create `frontend/src/api/announcement.js`**

```javascript
import request from './request.js';
export const getAnnouncements = (params) => request.get('/announcements', { params });
export const getAnnouncement = (id) => request.get(`/announcements/${id}`);
export const createAnnouncement = (data) => request.post('/announcements', data);
```

- [ ] **Step 2: Create `AnnouncementListView.vue`**

Template: `el-card` with `el-table`. Columns: title, category, publisher, priority badge, publish time, action (view).
Use `el-tag` for priority (NORMAL=info, URGENT=danger, TOP=warning).
Bottom: `el-pagination`.

Script: `loadData(page)` calls `getAnnouncements({skip: (page - 1) * 10, limit: 10})`.

- [ ] **Step 3: Create `AnnouncementDetailView.vue`**

Template: `el-card` with title, meta info (publisher, time, view count), content (`v-html`), back button.

Script: On mount, `getAnnouncement(route.params.id)`, then auto-call `readRecordApi.markAsRead(id)`.

- [ ] **Step 4: Create `AnnouncementFormView.vue`**

Template: `el-form` with fields: title, category (`el-select`), content (`el-input` type="textarea" for now), priority (`el-radio-group`), scopeType (`el-radio-group` ALL/DEPARTMENT), effectiveDate, expiryDate (`el-date-picker`), isCommentEnabled (`el-switch`).

Script: On submit, call `createAnnouncement(form)`, then `router.push('/announcements')`.

- [ ] **Step 5: Add routes**

```javascript
{ path: '/announcements', component: () => import('@/views/announcement/AnnouncementListView.vue') },
{ path: '/announcements/:id', component: () => import('@/views/announcement/AnnouncementDetailView.vue') },
{ path: '/announcements/create', component: () => import('@/views/announcement/AnnouncementFormView.vue') },
```

- [ ] **Step 6: Add nav menu in `App.vue` (optional)**

Simple sidebar with links: 公告列表, 发布公告, 分类管理.

- [ ] **Step 7: Test end-to-end flow**

1. Login → 2. Create announcement → 3. View list → 4. Click detail → 5. Back to list.
Expected: All pages work, data persists.

- [ ] **Step 8: Commit**

```bash
git add frontend/src/
git commit -m "feat: announcement list, detail, and create form frontend"
```

---

### Task 12: Basic Read Record Backend

**Files:**
- Create: `backend/app/services/read_record_service.py`
- Create: `backend/app/api/v1/read_records.py`
- Modify: `backend/app/api/v1/router.py`

**Interfaces:**
- Consumes: `read_record_crud`
- Produces: `POST /api/read-records/{announcement_id}/read`

- [ ] **Step 1: Create `backend/app/services/read_record_service.py`**

```python
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.read_record import read_record_crud
from app.models.read_record import ReadRecord
from app.models.user import User


class ReadRecordService:
    async def mark_as_read(
        self, db: AsyncSession, *, announcement_id: int, current_user: User
    ) -> ReadRecord:
        record = await read_record_crud.get_by_announcement_and_user(
            db, announcement_id=announcement_id, user_id=current_user.id
        )
        if not record:
            record = await read_record_crud.create_for_user(
                db, announcement_id=announcement_id, user_id=current_user.id
            )
        if record.read_status == "UNREAD":
            record.read_status = "READ"
            record.read_time = datetime.now(timezone.utc)
            db.add(record)
            await db.commit()
            await db.refresh(record)
        return record


read_record_service = ReadRecordService()
```

- [ ] **Step 2: Create `backend/app/api/v1/read_records.py`**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.read_record import ReadRecordOut
from app.services.read_record_service import read_record_service

router = APIRouter()


@router.post("/{announcement_id}/read", response_model=ApiResponse[ReadRecordOut])
async def mark_as_read(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = await read_record_service.mark_as_read(
        db, announcement_id=announcement_id, current_user=current_user
    )
    return ApiResponse.success(ReadRecordOut.model_validate(record))
```

- [ ] **Step 3: Update `backend/app/api/v1/router.py`**

```python
from fastapi import APIRouter

from app.api.v1 import auth, users, roles, departments, categories, announcements, read_records

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
api_router.include_router(categories.router, prefix="/categories", tags=["categories"])
api_router.include_router(announcements.router, prefix="/announcements", tags=["announcements"])
api_router.include_router(read_records.router, prefix="/read-records", tags=["read-records"])
```

- [ ] **Step 4: Test read record**

View an announcement detail, then check database:
```sql
SELECT * FROM read_record WHERE announcement_id = 1 AND user_id = 1;
```
Expected: read_status = 'READ', read_time is set.

Or call directly:
```bash
curl -X POST http://localhost:8000/api/read-records/1/read \
  -H "Authorization: Bearer <token>"
```

- [ ] **Step 5: Commit**

```bash
git add backend/
git commit -m "feat: basic read record backend with mark-as-read endpoint"
```

---

### Task 13: End-to-End Integration Test (M1 Closure)

**Files:**
- Modify: Any remaining integration gaps

**Goal:** Verify complete M1 flow: Login → Create Category → Publish Announcement → View List → View Detail → Read Record Updated.

- [ ] **Step 1: Full manual test checklist**

| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Open `/login`, enter admin/admin123 | Login success, token saved, redirected |
| 2 | Navigate to `/categories` | See 5 default categories |
| 3 | Add new category "测试分类" | Appears in table |
| 4 | Navigate to `/announcements/create` | Form loads |
| 5 | Fill title, select category, set dates, click submit | Announcement created, redirected to list |
| 6 | View announcement list | New announcement appears with correct info |
| 7 | Click "查看" | Detail page shows content, view count = 1 |
| 8 | Check database read_record | Status = READ for current user |
| 9 | Logout and login as different user (if available) | Can view but read_record shows UNREAD |

- [ ] **Step 2: Fix any discovered issues**

- [ ] **Step 3: Commit M1 closure**

```bash
git add .
git commit -m "feat: M1 core chain complete - auth, category, announcement CRUD, read record"
```

---

## M1 Self-Review Checklist

- [ ] Spec coverage: All M1 features (login, category CRUD, announcement publish/list/detail, read record) have corresponding tasks.
- [ ] No placeholders: Every task has concrete steps, file paths, and code snippets.
- [ ] Type consistency: `ApiResponse[T]` used uniformly. Entity fields match Alembic schema. Pydantic field names match frontend expectations.
- [ ] Security: All routers except `/api/auth/**` require authentication. Category mutations require `ROLE_SYS_ADMIN`. Announcement creation requires `ROLE_DEPT_ADMIN` or `ROLE_SYS_ADMIN`.

---

**Plan saved. Ready for execution via subagent-driven-development or executing-plans.**
