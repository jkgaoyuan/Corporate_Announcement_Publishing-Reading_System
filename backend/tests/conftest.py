import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.db import Base, get_db
from app.core.security import get_password_hash, create_access_token


@pytest_asyncio.fixture
async def db_engine():
    """Create a fresh SQLite in-memory database for each test."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        future=True,
        echo=False,
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db(db_engine):
    """Provide an async session bound to the in-memory engine."""
    async_session = async_sessionmaker(
        bind=db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )
    session = async_session()
    yield session
    await session.close()


@pytest_asyncio.fixture
async def client(db, db_engine):
    """Provide an HTTP client with DB dependency overridden."""
    async def override_get_db():
        yield db

    # Configure middleware to use the same in-memory database
    async_session = async_sessionmaker(
        bind=db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )
    app.state.audit_log_session_factory = async_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
    if hasattr(app.state, "audit_log_session_factory"):
        delattr(app.state, "audit_log_session_factory")


@pytest_asyncio.fixture
async def seeded_roles(db):
    """Seed standard roles required by RBAC."""
    from app.models.role import Role

    roles_data = [
        {"name": "员工", "code": "ROLE_EMPLOYEE", "status": 1},
        {"name": "部门管理员", "code": "ROLE_DEPT_ADMIN", "status": 1},
        {"name": "系统管理员", "code": "ROLE_SYS_ADMIN", "status": 1},
    ]
    roles = []
    for data in roles_data:
        role = Role(**data)
        db.add(role)
        roles.append(role)
    await db.commit()
    return roles


# ===== Helper factory functions =====

async def create_user(
    db: AsyncSession,
    username: str,
    password: str = "testpass",
    real_name: str = None,
    status: int = 1,
    role_codes: list = None,
    department_id: int = None,
):
    """Create a user with optional roles."""
    from app.models.user import User
    from app.models.role import Role
    from sqlalchemy import select

    user = User(
        username=username,
        password=get_password_hash(password),
        real_name=real_name or username,
        status=status,
        department_id=department_id,
    )
    db.add(user)
    await db.flush()

    if role_codes:
        result = await db.execute(select(Role).where(Role.code.in_(role_codes)))
        roles = result.scalars().all()
        # Directly insert into association table to avoid lazy-load in async mode
        from app.models.user import user_role
        for role in roles:
            await db.execute(user_role.insert().values(user_id=user.id, role_id=role.id))
        await db.flush()

    await db.commit()
    return user


def auth_headers(username: str) -> dict:
    """Generate Authorization header for a given username."""
    token = create_access_token(subject=username)
    return {"Authorization": f"Bearer {token}"}


async def create_category(
    db: AsyncSession,
    name: str = "测试分类",
    code: str = "TEST_CAT",
    sort_order: int = 0,
    status: int = 1,
):
    """Create a category."""
    from app.models.category import Category

    category = Category(name=name, code=code, sort_order=sort_order, status=status)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def create_announcement_payload(category_id: int, overrides: dict = None):
    """Build a standard AnnouncementCreate payload."""
    payload = {
        "title": "测试公告",
        "content": "这是测试公告内容",
        "summary": "测试摘要",
        "category_id": category_id,
        "priority": "NORMAL",
        "status": "PUBLISHED",
        "scope_type": "ALL",
        "is_comment_enabled": True,
    }
    if overrides:
        payload.update(overrides)
    return payload
