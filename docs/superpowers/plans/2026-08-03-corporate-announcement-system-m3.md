# 公司公告发布与阅读系统 — M3 管理增强与上线计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现自动归档定时任务、统计报表与可视化、Excel/CSV 导出、操作审计日志、Docker Compose 部署配置、生产环境优化、端到端测试。

**Architecture:** 后端 FastAPI + SQLAlchemy 2.0 async + PostgreSQL，前端 Vue 3 + Element Plus + Pinia。RESTful API 统一响应格式。新增 APScheduler 定时任务、openpyxl 导出、FastAPI middleware 审计、Docker 多容器编排。

**Tech Stack:** Python 3.10, FastAPI 0.110+, SQLAlchemy 2.0 async, Alembic, APScheduler, openpyxl, pytest, Vue 3.4, Element Plus 2.5, PostgreSQL 15, Redis 7, ECharts, Docker Compose

## Global Constraints

- 延续 M1/M2 所有约束（统一响应格式、bcrypt、数据库迁移、Pydantic 校验、FastAPI 依赖注入权限、Axios 拦截器）
- 审计日志必须记录：用户 ID、操作、模块、URL、方法、IP、参数、结果、耗时
- Docker 构建必须内置大陆镜像源替换（sed 修改 sources.list / 配置 registry）
- 生产配置禁止使用 `SQL_ECHO=true`
- 定时任务必须配置开关（`APP_JOB_ARCHIVE_ENABLED` 环境变量 / Settings）

## M3 File Structure (New/Modified)

### Backend

| File | Responsibility |
|------|---------------|
| `backend/app/jobs/archive.py` | 每日凌晨自动归档过期公告（APScheduler） |
| `backend/app/middleware/audit_log.py` | FastAPI middleware 拦截请求记录操作审计 |
| `backend/app/services/statistics.py` | 统计报表聚合查询 |
| `backend/app/services/excel_export.py` | openpyxl 导出阅读统计/未读名单 |
| `backend/app/api/routes/statistics.py` | 统计报表接口 |
| `backend/app/api/routes/export.py` | 导出接口 |
| `backend/app/api/routes/audit_log.py` | 审计日志查询接口 |
| `backend/app/schemas/statistics.py` | 统计看板 Pydantic schema |
| `backend/app/repositories/announcement.py` | 公告查询方法扩展 |
| `backend/app/models/audit_log.py` | 审计日志模型 |
| `backend/app/core/config.py` | 环境变量驱动的 Pydantic Settings |
| `backend/.env.example` | 生产环境配置示例 |
| `backend/requirements.txt` | Python 依赖（含 openpyxl、apscheduler） |

### Frontend

| File | Responsibility |
|------|---------------|
| `src/views/statistics/StatisticsDashboardView.vue` | 统计看板（ECharts 图表） |
| `src/views/system/AuditLogView.vue` | 审计日志查询页面 |
| `src/api/statistics.js` | 统计 API |
| `src/api/export.js` | 导出 API |
| `src/api/auditLog.js` | 审计日志 API |

### Docker

| File | Responsibility |
|------|---------------|
| `docker/docker-compose.yml` | PostgreSQL + Redis + Backend + Frontend Nginx |
| `docker/Dockerfile-backend` | 后端多阶段构建（Python + Uvicorn） |
| `docker/Dockerfile-frontend` | 前端构建（Node build + Nginx serve） |
| `docker/nginx.conf` | Nginx 反向代理配置 |

---

## M3 Tasks

### Task 1: Automatic Archive Scheduled Job

**Files:**
- Create: `backend/app/jobs/archive.py`
- Modify: `backend/app/repositories/announcement.py`
- Modify: `backend/app/main.py`
- Modify: `backend/app/core/config.py`

**Interfaces:**
- Produces: Daily cron job at 02:00 to archive expired announcements

- [ ] **Step 1: Create `backend/app/jobs/archive.py`**

```python
import logging
from datetime import date

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import settings
from app.db.session import async_session
from app.repositories.announcement import AnnouncementRepository

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()

if settings.APP_JOB_ARCHIVE_ENABLED:

    @scheduler.scheduled_job(
        CronTrigger(hour=2, minute=0),
        id="archive_expired_announcements",
        replace_existing=True,
    )
    async def archive_expired_announcements() -> None:
        async with async_session() as db:
            repo = AnnouncementRepository(db)
            expired = await repo.find_by_status_and_expiry_date_before(
                "PUBLISHED", date.today()
            )
            for ann in expired:
                ann.status = "ARCHIVED"
                ann.is_comment_enabled = False
            await db.commit()
            logger.info("Archived %d expired announcements", len(expired))
```

- [ ] **Step 2: Add query method to `backend/app/repositories/announcement.py`**

```python
from datetime import date
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.announcement import Announcement


class AnnouncementRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_status_and_expiry_date_before(
        self, status: str, expiry_before: date
    ) -> Sequence[Announcement]:
        result = await self.db.execute(
            select(Announcement).where(
                Announcement.status == status,
                Announcement.expiry_date < expiry_before,
            )
        )
        return result.scalars().all()
```

- [ ] **Step 3: Enable scheduling in `backend/app/main.py`**

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.jobs.archive import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.APP_JOB_ARCHIVE_ENABLED:
        scheduler.start()
    yield
    if scheduler.running:
        scheduler.shutdown(wait=False)


app = FastAPI(title="Corporate Announcement System", lifespan=lifespan)
```

- [ ] **Step 4: Add job config to `backend/app/core/config.py`**

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    APP_ENV: str = "development"
    DATABASE_URL: str = (
        "postgresql+asyncpg://dev_user:dev_pass@localhost:5432/announcement_db"
    )
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET: str = "change-me-in-production"
    JWT_EXPIRATION: int = 86400

    APP_JOB_ARCHIVE_ENABLED: bool = True
    SQL_ECHO: bool = False

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"


settings = Settings()
```

- [ ] **Step 5: Test job (manually trigger)**

Temporarily change the trigger to `CronTrigger(second="*/30")`, create an expired announcement, and verify it becomes `ARCHIVED`.

- [ ] **Step 6: Commit**

```bash
git add backend/
git commit -m "feat: automatic archive scheduled job at 2 AM daily"
```

---

### Task 2: Statistics Dashboard Backend

**Files:**
- Create: `backend/app/services/statistics.py`
- Create: `backend/app/api/routes/statistics.py`
- Create: `backend/app/schemas/statistics.py`
- Modify: `backend/app/main.py` (include router)

**Interfaces:**
- Produces: `GET /api/statistics/dashboard` → `{totalAnnouncements, totalReaders, avgReadRate, trend[], departmentRates[]}`

- [ ] **Step 1: Create Pydantic schemas in `backend/app/schemas/statistics.py`**

```python
from datetime import date

from pydantic import BaseModel, ConfigDict


class AnnouncementTrendItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    date: date
    published_count: int
    read_count: int


class DepartmentReadRateItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    department_name: str
    total_users: int
    read_count: int
    read_rate: float


class StatisticsDashboardResponse(BaseModel):
    total_announcements: int
    total_readers: int
    avg_read_rate: float
    trend: list[AnnouncementTrendItem]
    department_rates: list[DepartmentReadRateItem]
```

- [ ] **Step 2: Create `backend/app/services/statistics.py`**

```python
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.announcement import Announcement
from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User
from app.schemas.statistics import (
    AnnouncementTrendItem,
    DepartmentReadRateItem,
    StatisticsDashboardResponse,
)


class StatisticsService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_dashboard(self) -> StatisticsDashboardResponse:
        total_announcements = await self._total_announcements()
        total_readers, avg_read_rate = await self._reader_stats()
        trend = await self._trend()
        department_rates = await self._department_rates()
        return StatisticsDashboardResponse(
            total_announcements=total_announcements,
            total_readers=total_readers,
            avg_read_rate=avg_read_rate,
            trend=trend,
            department_rates=department_rates,
        )

    async def _total_announcements(self) -> int:
        result = await self.db.execute(
            select(func.count(Announcement.id)).where(
                Announcement.status.in_(["PUBLISHED", "ARCHIVED"])
            )
        )
        return result.scalar() or 0

    async def _reader_stats(self) -> tuple[int, float]:
        total_records_result = await self.db.execute(
            select(func.count(ReadRecord.id))
        )
        total_records = total_records_result.scalar() or 0

        read_records_result = await self.db.execute(
            select(func.count(ReadRecord.id)).where(ReadRecord.read_status == "READ")
        )
        read_records = read_records_result.scalar() or 0

        total_readers_result = await self.db.execute(
            select(func.count(func.distinct(ReadRecord.user_id))).where(
                ReadRecord.read_status == "READ"
            )
        )
        total_readers = total_readers_result.scalar() or 0

        avg_read_rate = round(read_records / total_records, 4) if total_records else 0.0
        return total_readers, avg_read_rate

    async def _trend(self) -> list[AnnouncementTrendItem]:
        start = date.today() - timedelta(days=29)
        rows = await self.db.execute(
            select(
                func.date(Announcement.created_at).label("dt"),
                func.count(Announcement.id).label("published_count"),
                func.coalesce(func.sum(Announcement.view_count), 0).label("read_count"),
            )
            .where(Announcement.created_at >= start)
            .group_by(func.date(Announcement.created_at))
            .order_by("dt")
        )
        return [
            AnnouncementTrendItem(
                date=row.dt,
                published_count=row.published_count,
                read_count=int(row.read_count),
            )
            for row in rows.all()
        ]

    async def _department_rates(self) -> list[DepartmentReadRateItem]:
        dept_rows = await self.db.execute(
            select(
                Department.id,
                Department.name.label("department_name"),
                func.count(User.id).label("total_users"),
            )
            .join(User, User.department_id == Department.id)
            .where(User.status == 1)
            .group_by(Department.id, Department.name)
        )

        read_rows = await self.db.execute(
            select(
                Department.id,
                func.count(func.distinct(ReadRecord.user_id)).label("read_count"),
            )
            .select_from(ReadRecord)
            .join(User, User.id == ReadRecord.user_id)
            .join(Department, Department.id == User.department_id)
            .where(ReadRecord.read_status == "READ")
            .group_by(Department.id)
        )
        read_map = {row.id: row.read_count for row in read_rows.all()}

        return [
            DepartmentReadRateItem(
                department_name=row.department_name,
                total_users=row.total_users,
                read_count=read_map.get(row.id, 0),
                read_rate=(
                    round(read_map.get(row.id, 0) / row.total_users, 4)
                    if row.total_users
                    else 0.0
                ),
            )
            for row in dept_rows.all()
        ]
```

- [ ] **Step 3: Create `backend/app/api/routes/statistics.py`**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.schemas.common import ApiResponse
from app.schemas.statistics import StatisticsDashboardResponse
from app.services.statistics import StatisticsService

router = APIRouter(prefix="/statistics", tags=["statistics"])


@router.get("/dashboard", response_model=ApiResponse[StatisticsDashboardResponse])
async def dashboard(
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles("DEPT_ADMIN", "SYS_ADMIN")),
):
    service = StatisticsService(db)
    data = await service.get_dashboard()
    return ApiResponse.success(data)
```

`backend/app/schemas/common.py`:

```python
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int
    message: str
    data: T | None = None

    @classmethod
    def success(cls, data: T | None = None, message: str = "success") -> "ApiResponse[T]":
        return cls(code=200, message=message, data=data)

    @classmethod
    def error(cls, code: int, message: str) -> "ApiResponse[T]":
        return cls(code=code, message=message, data=None)
```

- [ ] **Step 4: Test dashboard API**

```bash
curl http://localhost:8000/api/statistics/dashboard -H "Authorization: Bearer <token>"
```

- [ ] **Step 5: Commit**

```bash
git add backend/
git commit -m "feat: statistics dashboard backend with trend and department rates"
```

---

### Task 3: Statistics Dashboard Frontend

**Files:**
- Create: `frontend/src/api/statistics.js`
- Create: `frontend/src/views/statistics/StatisticsDashboardView.vue`
- Modify: `frontend/src/router/index.js`

**Interfaces:**
- Consumes: `GET /api/statistics/dashboard`
- Produces: ECharts charts (line chart for trend, bar chart for department rates, stat cards)

- [ ] **Step 1: Install ECharts**

Run: `cd frontend && npm install echarts vue-echarts`

- [ ] **Step 2: Create `frontend/src/api/statistics.js`**

```javascript
import request from './request.js';
export const getDashboard = () => request.get('/statistics/dashboard');
```

- [ ] **Step 3: Create `StatisticsDashboardView.vue`**

Template: 4 stat cards (total announcements, total readers, avg read rate, unread count). Below: `v-chart` line chart (trend), `v-chart` bar chart (department rates).

Script: On mount, `getDashboard()` and set chart options.

- [ ] **Step 4: Add route**

```javascript
{ path: '/statistics', component: () => import('@/views/statistics/StatisticsDashboardView.vue') }
```

- [ ] **Step 5: Commit**

```bash
git add frontend/src/
git commit -m "feat: statistics dashboard with ECharts charts"
```

---

### Task 4: Excel/CSV Export

**Files:**
- Modify: `backend/requirements.txt` (add openpyxl)
- Create: `backend/app/services/excel_export.py`
- Create: `backend/app/api/routes/export.py`
- Modify: `backend/app/main.py` (include router)

**Interfaces:**
- Produces: `GET /api/exports/read-statistics?announcementId=1` → Excel file download

- [ ] **Step 1: Add openpyxl dependency**

```text
openpyxl==3.1.2
```

- [ ] **Step 2: Create export row model and service in `backend/app/services/excel_export.py`**

```python
import io
from dataclasses import dataclass
from datetime import datetime
from typing import Sequence

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User


@dataclass
class ReadStatisticsRow:
    real_name: str
    department_name: str
    read_status: str
    read_time: datetime | None


async def fetch_read_statistics(
    db: AsyncSession, announcement_id: int
) -> Sequence[ReadStatisticsRow]:
    result = await db.execute(
        select(
            User.real_name,
            Department.name.label("department_name"),
            ReadRecord.read_status,
            ReadRecord.read_time,
        )
        .join(User, User.id == ReadRecord.user_id)
        .join(Department, Department.id == User.department_id)
        .where(ReadRecord.announcement_id == announcement_id)
    )
    return [
        ReadStatisticsRow(
            real_name=row.real_name,
            department_name=row.department_name,
            read_status=row.read_status,
            read_time=row.read_time,
        )
        for row in result.all()
    ]


async def build_read_statistics_excel(
    db: AsyncSession, announcement_id: int
) -> io.BytesIO:
    rows = await fetch_read_statistics(db, announcement_id)

    wb = Workbook()
    ws = wb.active
    ws.title = "阅读统计"
    ws.append(["用户姓名", "部门", "阅读状态", "阅读时间"])

    header_font = Font(bold=True)
    for cell in ws[1]:
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row in rows:
        ws.append(
            [
                row.real_name,
                row.department_name,
                row.read_status,
                row.read_time.strftime("%Y-%m-%d %H:%M:%S") if row.read_time else "",
            ]
        )

    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                max_length = max(max_length, len(str(cell.value)))
            except Exception:
                pass
        ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf
```

- [ ] **Step 3: Create `backend/app/api/routes/export.py`**

```python
from urllib.parse import quote

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.db.session import get_db
from app.services.excel_export import build_read_statistics_excel

router = APIRouter(prefix="/exports", tags=["exports"])


@router.get("/read-statistics")
async def export_read_statistics(
    announcement_id: int = Query(..., ge=1),
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles("DEPT_ADMIN", "SYS_ADMIN")),
):
    buf = await build_read_statistics_excel(db, announcement_id)
    filename = quote("阅读统计.xlsx")
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{filename}"
        },
    )
```

- [ ] **Step 4: Add export button to frontend**

In `ReadStatistics.vue`, add `el-button` link: ``window.open(`/api/exports/read-statistics?announcementId=${props.announcementId}`)``.

- [ ] **Step 5: Test export**

Click export button. Expected: Excel file downloaded with correct data.

- [ ] **Step 6: Commit**

```bash
git add backend/src/ frontend/src/
git commit -m "feat: Excel export for read statistics using openpyxl"
```

---

### Task 5: Audit Log Backend (FastAPI Middleware)

**Files:**
- Create: `backend/app/middleware/audit_log.py`
- Create: `backend/app/models/audit_log.py`
- Create: `backend/app/api/routes/audit_log.py`
- Create: `backend/app/schemas/audit_log.py`
- Modify: `backend/app/main.py` (add middleware and router)

**Interfaces:**
- Produces: Automatic audit logging for all API routes, `GET /api/audit-logs`

- [ ] **Step 1: Create `backend/app/models/audit_log.py`**

```python
from sqlalchemy import BigInteger, Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func

from app.db.base import Base


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True, index=True)
    operation = Column(String(100), nullable=True)
    module = Column(String(100), nullable=True)
    request_url = Column(String(500), nullable=False)
    request_method = Column(String(10), nullable=False)
    ip = Column(String(50), nullable=True)
    params = Column(Text, nullable=True)
    result = Column(String(50), nullable=True)
    duration = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

- [ ] **Step 2: Create `backend/app/middleware/audit_log.py`**

```python
import json
import logging
import time
from urllib.parse import parse_qs

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.db.session import async_session
from app.models.audit_log import AuditLog

logger = logging.getLogger(__name__)


class AuditLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = int((time.time() - start) * 1000)
        await self._save_log(request, response, duration)
        return response

    async def _save_log(
        self, request: Request, response, duration: int
    ) -> None:
        try:
            user_id = getattr(request.state, "user_id", None)
            operation = getattr(
                request.state, "operation", f"{request.method} {request.url.path}"
            )
            module = getattr(
                request.state, "module", request.url.path.strip("/").split("/")[0]
            )
            body = await self._peek_body(request)
            params = json.dumps(
                {"query": dict(request.query_params), "body": body},
                ensure_ascii=False,
                default=str,
            )

            log = AuditLog(
                user_id=user_id,
                operation=operation,
                module=module,
                request_url=str(request.url.path),
                request_method=request.method,
                ip=request.client.host if request.client else None,
                params=params,
                result="SUCCESS" if response.status_code < 400 else "FAIL",
                duration=duration,
            )
            async with async_session() as db:
                db.add(log)
                await db.commit()
        except Exception:
            logger.exception("Failed to write audit log")

    async def _peek_body(self, request: Request):
        if request.method in ("GET", "DELETE", "HEAD", "OPTIONS"):
            return None
        try:
            body = await request.body()
            if not body:
                return None
            return json.loads(body)
        except Exception:
            return {"raw": body.decode("utf-8", errors="replace")}
```

- [ ] **Step 3: Register middleware in `backend/app/main.py`**

```python
from app.middleware.audit_log import AuditLogMiddleware

app.add_middleware(AuditLogMiddleware)
```

- [ ] **Step 4: Create `backend/app/schemas/audit_log.py`**

```python
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int | None
    operation: str | None
    module: str | None
    request_url: str
    request_method: str
    ip: str | None
    params: str | None
    result: str | None
    duration: int
    created_at: datetime


class PageResponse(BaseModel):
    total: int
    items: list
    page: int
    size: int
```

- [ ] **Step 5: Create `backend/app/api/routes/audit_log.py`**

```python
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.schemas.audit_log import AuditLogResponse, PageResponse
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/audit-logs", tags=["audit-logs"])


@router.get("", response_model=ApiResponse[PageResponse])
async def list_audit_logs(
    module: str | None = Query(None),
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
    page: int = Query(0, ge=0),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles("SYS_ADMIN")),
):
    stmt = select(AuditLog).order_by(AuditLog.created_at.desc())
    if module:
        stmt = stmt.where(AuditLog.module.ilike(f"%{module}%"))
    if start_date:
        stmt = stmt.where(AuditLog.created_at >= start_date)
    if end_date:
        stmt = stmt.where(AuditLog.created_at <= end_date)

    total_result = await db.execute(
        select(func.count()).select_from(stmt.subquery())
    )
    total = total_result.scalar() or 0

    result = await db.execute(stmt.offset(page * size).limit(size))
    items = [AuditLogResponse.model_validate(row) for row in result.scalars().all()]

    return ApiResponse.success(
        PageResponse(total=total, items=items, page=page, size=size)
    )
```

- [ ] **Step 6: Test audit logging**

Call any API. Check `audit_log` table. Expected: New row with URL, method, duration.

- [ ] **Step 7: Commit**

```bash
git add backend/
git commit -m "feat: operation audit logging with FastAPI middleware"
```

---

### Task 6: Audit Log Frontend

**Files:**
- Create: `frontend/src/api/auditLog.js`
- Create: `frontend/src/views/system/AuditLogView.vue`
- Modify: `frontend/src/router/index.js`

**Interfaces:**
- Consumes: `GET /api/audit-logs`

- [ ] **Step 1: Create `frontend/src/api/auditLog.js`**

```javascript
import request from './request.js';
export const getAuditLogs = (params) => request.get('/audit-logs', { params });
```

- [ ] **Step 2: Create `AuditLogView.vue`**

Template: `el-table` with columns: operation, module, URL, method, IP, duration, createdAt. Filters: module input, date range picker.

- [ ] **Step 3: Add route**

```javascript
{ path: '/system/audit-logs', component: () => import('@/views/system/AuditLogView.vue') }
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/
git commit -m "feat: audit log query frontend"
```

---

### Task 7: Docker Compose Configuration

**Files:**
- Create: `docker/docker-compose.yml`
- Create: `docker/Dockerfile-backend`
- Create: `docker/Dockerfile-frontend`
- Create: `docker/nginx.conf`

**Interfaces:**
- Produces: `docker compose up -d` starts full stack

- [ ] **Step 1: Create `docker/Dockerfile-backend`**

```dockerfile
# Build stage
FROM python:3.10-slim AS builder

RUN sed -i \
    's/deb.debian.org/mirrors.aliyun.com/g; s/security.debian.org/mirrors.aliyun.com/g' \
    /etc/apt/sources.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir \
    --index-url https://mirrors.aliyun.com/pypi/simple/ \
    -r requirements.txt

# Runtime stage
FROM python:3.10-slim

RUN sed -i \
    's/deb.debian.org/mirrors.aliyun.com/g; s/security.debian.org/mirrors.aliyun.com/g' \
    /etc/apt/sources.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini .

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    SQL_ECHO=false

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 2: Create `docker/Dockerfile-frontend`**

```dockerfile
# Build stage
FROM node:18-alpine AS builder

RUN sed -i 's/dl-cdn.alpinelinux.org/mirrors.aliyun.com/g' /etc/apk/repositories

WORKDIR /app
COPY package*.json ./
RUN npm config set registry https://registry.npmmirror.com \
    && npm install
COPY . .
RUN npm run build

# Serve stage
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

- [ ] **Step 3: Create `docker/nginx.conf`**

```nginx
server {
    listen 80;
    location / {
        root /usr/share/nginx/html;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

- [ ] **Step 4: Create `docker/docker-compose.yml`**

```yaml
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: announcement_db
      POSTGRES_USER: dev_user
      POSTGRES_PASSWORD: dev_pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build:
      context: ../backend
      dockerfile: ../docker/Dockerfile-backend
    environment:
      APP_ENV: production
      DATABASE_URL: postgresql+asyncpg://dev_user:dev_pass@postgres:5432/announcement_db
      REDIS_URL: redis://redis:6379/0
      JWT_SECRET: ${JWT_SECRET:-change-me-in-production}
      JWT_EXPIRATION: 86400
      APP_JOB_ARCHIVE_ENABLED: "true"
      SQL_ECHO: "false"
      LOG_LEVEL: INFO
    depends_on:
      - postgres
      - redis
    ports:
      - "8000:8000"

  frontend:
    build:
      context: ../frontend
      dockerfile: ../docker/Dockerfile-frontend
    depends_on:
      - backend
    ports:
      - "80:80"

volumes:
  postgres_data:
```

- [ ] **Step 5: Test Docker build**

Run: `cd docker && docker compose build`
Expected: All images build successfully.

- [ ] **Step 6: Commit**

```bash
git add docker/
git commit -m "feat: Docker Compose setup with PostgreSQL, Redis, Backend, Frontend Nginx"
```

---

### Task 8: Production Configuration

**Files:**
- Create: `backend/.env.example`
- Modify: `backend/app/core/config.py`
- Modify: `backend/app/db/session.py`
- Modify: `docker/Dockerfile-backend`

**Interfaces:**
- Produces: Production-ready config with asyncpg pool, logging, no SQL echo

- [ ] **Step 1: Create `backend/.env.example`**

```text
APP_ENV=production
DATABASE_URL=postgresql+asyncpg://dev_user:dev_pass@localhost:5432/announcement_db
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=change-me-in-production
JWT_EXPIRATION=86400
APP_JOB_ARCHIVE_ENABLED=true
SQL_ECHO=false
LOG_LEVEL=INFO
```

- [ ] **Step 2: Update `backend/app/core/config.py`**

Use the Pydantic `Settings` from Task 1. Ensure `SQL_ECHO` defaults to `False` and is overridable via environment variable.

- [ ] **Step 3: Use config in `backend/app/db/session.py`**

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.SQL_ECHO,
    future=True,
    pool_pre_ping=True,
)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session
```

- [ ] **Step 4: Add Uvicorn production CMD in `docker/Dockerfile-backend`**

Already set in Task 7:

```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Optional: add `--workers 2` if the container has enough CPU/memory.

- [ ] **Step 5: Commit**

```bash
git add backend/.env.example backend/app/core/config.py backend/app/db/session.py docker/Dockerfile-backend
git commit -m "feat: production configuration with asyncpg pool and environment variables"
```

---

### Task 9: End-to-End Testing and Bug Fixes

**Files:**
- Modify: Any files with discovered issues

**Goal:** Verify complete system functionality, fix bugs, ensure stability.

- [ ] **Step 1: Create E2E test checklist**

| Module | Test Case | Expected |
|--------|-----------|----------|
| Auth | Login with valid credentials | Token returned, redirected to home |
| Auth | Login with invalid password | 401 error, stay on login page |
| Auth | Access protected route without token | Redirected to login |
| Auth | Token expiration | Auto logout, redirect to login |
| Category | CRUD operations | All operations succeed with correct permissions |
| Announcement | Publish with all fields | Announcement created, attachments saved, scope set |
| Announcement | View detail | Content renders, view count increments, read record created |
| Push | Directed push to department | Only target department users see announcement |
| Popup | Login with unread announcements | Popup shows unread list |
| Comment | Post comment and reply | Comment appears, reply nested correctly |
| Comment | Like comment | Like count increments |
| Comment | Admin closes comments | Comment section hidden/disabled |
| Search | Search by keyword | Results match keyword in title or content |
| Search | Filter by category and date | Results match all filters |
| Archive | Manual archive | Status changes to ARCHIVED, comments disabled |
| Archive | Automatic archive (simulate) | Expired announcement archived by cron job |
| Statistics | View dashboard | Charts render with correct data |
| Export | Export read statistics | Excel file downloads with correct data |
| Audit | Perform action, check audit log | Log entry created with correct details |
| Docker | `docker compose up` | All services start, app accessible on port 80 |

- [ ] **Step 2: Performance test**

Run: `curl -w "@curl-format.txt" -o /dev/null -s "http://localhost:8000/api/announcements?page=0&size=10"`
Expected: Response time < 500ms.

- [ ] **Step 3: Security test**

- Try SQL injection in search: `' OR 1=1 --`
- Try XSS in comment: `<script>alert('xss')</script>`
- Try accessing admin endpoint as employee
Expected: All blocked or sanitized.

- [ ] **Step 4: Fix all discovered issues**

- [ ] **Step 5: Final commit**

```bash
git add .
git commit -m "fix: M3 bug fixes and final polish"
git tag -a v1.0.0 -m "公司公告发布与阅读系统 v1.0.0"
```

---

## M3 Self-Review Checklist

- [ ] Spec coverage: All M3 features (auto archive, statistics, export, audit log, Docker, production config, E2E test) have tasks.
- [ ] No placeholders: Every task has concrete file paths and commands.
- [ ] Docker: Multi-stage build, mainland mirror configured, env vars used for secrets.
- [ ] Security: Prod config disables SQL echo, uses environment variables for JWT secret.

---

**All 3 milestone plans complete.**

**Execution options:**

1. **Subagent-Driven (recommended)** - Dispatch a fresh subagent per task, review between tasks, fast iteration
2. **Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach do you prefer?**
