# 公司公告发布与阅读系统 — M2 完整功能实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 M1 核心链路基础上，实现富文本编辑、附件上传、封面图、定向推送、阅读追踪、弹窗提醒、评论互动、搜索筛选、置顶/紧急标记、手动归档、催读功能。

**Architecture:** 延续 M1 的 FastAPI + Vue 3 架构。新增文件上传（Multipart）、富文本编辑器（WangEditor）、定时归档逻辑（APScheduler）。

**Tech Stack:** Python 3.10, FastAPI 0.110+, SQLAlchemy 2.0 async, Alembic, python-jose + passlib, Pydantic v2, asyncpg, bleach (XSS), APScheduler, openpyxl (Excel), pytest, Vue 3.4, Element Plus 2.5, PostgreSQL 15, WangEditor

## Global Constraints

- 延续 M1 所有约束（统一响应格式 `ApiResponse`、bcrypt、Alembic、Pydantic 校验、`Depends(require_roles(...))` 角色鉴权、Axios 拦截器）
- 富文本内容必须经过 XSS 白名单过滤（bleach）
- 附件单文件最大 50MB，类型白名单：pdf, doc, docx, xls, xlsx, jpg, png
- 搜索接口响应 < 500ms（分页 + 索引）

## M2 File Structure (New/Modified)

### Backend

| File | Responsibility |
|------|---------------|
| `backend/app/core/config.py` | 上传路径、文件大小等配置 |
| `backend/app/utils/xss.py` | 富文本 XSS 白名单过滤 |
| `backend/app/models/announcement_scope.py` | 推送范围中间实体 |
| `backend/app/models/comment.py` | 评论实体 |
| `backend/app/models/attachment.py` | 附件实体 |
| `backend/app/models/reminder.py` | 催读记录实体 |
| `backend/app/schemas/announcement_update.py` | 公告更新 Schema |
| `backend/app/schemas/comment.py` | 评论 Schema |
| `backend/app/schemas/unread_popup.py` | 未读弹窗响应 Schema |
| `backend/app/schemas/read_statistics.py` | 阅读统计 Schema |
| `backend/app/schemas/remind.py` | 催读请求/结果 Schema |
| `backend/app/crud/announcement_scope.py` | 推送范围查询 |
| `backend/app/crud/comment.py` | 评论查询 |
| `backend/app/crud/attachment.py` | 附件查询 |
| `backend/app/crud/read_record.py` | 阅读记录查询 |
| `backend/app/crud/reminder.py` | 催读记录查询 |
| `backend/app/services/file_storage.py` | 文件上传/下载业务 |
| `backend/app/services/comment.py` | 评论业务 |
| `backend/app/api/v1/files.py` | 文件上传接口 |
| `backend/app/api/v1/comments.py` | 评论接口 |
| `backend/app/api/v1/read_records.py` | 阅读记录/催读接口 |
| `backend/app/api/v1/announcements.py` | 公告相关接口（修改） |
| `backend/app/jobs/archive.py` | 自动归档定时任务（APScheduler） |

### Frontend

| File | Responsibility |
|------|---------------|
| `src/components/WangEditor.vue` | 富文本编辑器封装 |
| `src/components/DepartmentTreeSelect.vue` | 部门树形选择器 |
| `src/views/announcement/AnnouncementEditView.vue` | 公告编辑页（复用表单） |
| `src/views/announcement/components/CommentSection.vue` | 评论列表与输入 |
| `src/views/announcement/components/UnreadPopup.vue` | 登录弹窗组件 |
| `src/views/announcement/components/ReadStatistics.vue` | 阅读统计与催读 |

---

## M2 Tasks

### Task 1: Rich Text Editor Backend (XSS Filter)

**Files:**
- Modify: `backend/pyproject.toml` (add bleach)
- Create: `backend/app/utils/xss.py`
- Modify: `backend/app/services/announcement.py`

**Interfaces:**
- Produces: HTML content sanitized via bleach whitelist

- [ ] **Step 1: Add bleach dependency to `pyproject.toml`**

```toml
[tool.poetry.dependencies]
bleach = "^6.1.0"
```

- [ ] **Step 2: Create `backend/app/utils/xss.py`**

```python
import bleach

ALLOWED_TAGS = bleach.ALLOWED_TAGS + [
    "img", "table", "thead", "tbody", "tr", "td", "th",
    "span", "div", "p", "br",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li", "strong", "em", "u", "s", "a",
]

ALLOWED_ATTRIBUTES = {
    **bleach.ALLOWED_ATTRIBUTES,
    "img": ["src", "alt", "width", "height"],
    "table": ["border", "cellpadding", "cellspacing", "width"],
    "td": ["colspan", "rowspan", "width"],
    "th": ["colspan", "rowspan", "width"],
    "a": ["href", "title"],
    "span": ["style"],
    "div": ["style"],
}

ALLOWED_PROTOCOLS = ["http", "https", "mailto", "ftp"]


def sanitize(html: str | None) -> str | None:
    if html is None:
        return None
    return bleach.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True,
    )
```

- [ ] **Step 3: Apply XSS filter in `AnnouncementService.create()`**

```python
from app.utils import xss
from app.models.announcement import Announcement
from app.schemas.announcement import AnnouncementCreate
from sqlalchemy.ext.asyncio import AsyncSession


async def create(db: AsyncSession, dto: AnnouncementCreate, current_user_id: int) -> Announcement:
    announcement = Announcement(
        title=dto.title,
        content=xss.sanitize(dto.content),
        category_id=dto.category_id,
        publisher_id=current_user_id,
        priority=dto.priority,
        scope_type=dto.scope_type,
        effective_date=dto.effective_date,
        expiry_date=dto.expiry_date,
        cover_image=dto.cover_image,
        is_comment_enabled=dto.is_comment_enabled,
        status="PUBLISHED",
    )
    db.add(announcement)
    await db.flush()
    # scope / read records / attachments handled in subsequent steps
    await db.commit()
    await db.refresh(announcement)
    return announcement
```

- [ ] **Step 4: Commit**

```bash
git add backend/
git commit -m "feat: XSS filter for rich text content using bleach"
```

---

### Task 2: Rich Text Editor Frontend

**Files:**
- Modify: `frontend/package.json` (add @wangeditor/editor, @wangeditor/editor-for-vue)
- Create: `frontend/src/components/WangEditor.vue`
- Modify: `frontend/src/views/announcement/AnnouncementFormView.vue`

**Interfaces:**
- Produces: `WangEditor.vue` component emitting HTML content

- [ ] **Step 1: Install WangEditor**

Run: `cd frontend && npm install @wangeditor/editor @wangeditor/editor-for-vue`

- [ ] **Step 2: Create `WangEditor.vue`**

Wrap `@wangeditor/editor-for-vue` with `v-model` binding. Toolbar config: include basic formatting + image + table + link. Exclude video/audio.

- [ ] **Step 3: Update `AnnouncementFormView.vue`**

Replace `el-input` textarea with `WangEditor` for content field.

- [ ] **Step 4: Test rich text**

Create announcement with bold text, table, image. View detail: formatting preserved. Check database: HTML stored.

- [ ] **Step 5: Commit**

```bash
git add frontend/
git commit -m "feat: integrate WangEditor rich text editor"
```

---

### Task 3: Attachment Upload Backend

**Files:**
- Create: `backend/app/models/attachment.py`
- Create: `backend/app/crud/attachment.py`
- Create: `backend/app/services/file_storage.py`
- Create: `backend/app/api/v1/files.py`
- Modify: `backend/app/services/announcement.py`

**Interfaces:**
- Produces: `POST /api/v1/files/upload` → `{fileName, filePath, fileSize}`, `GET /api/v1/files/{filename}` for download

- [ ] **Step 1: Add upload config to `backend/app/core/config.py`**

```python
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://user:pass@localhost/announcements"
    upload_path: Path = Path("./uploads")
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    allowed_extensions: set[str] = {"pdf", "doc", "docx", "xls", "xlsx", "jpg", "png"}


settings = Settings()
```

- [ ] **Step 2: Create `backend/app/models/attachment.py`**

```python
import datetime
from sqlalchemy import Integer, String, BigInteger, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base_class import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    announcement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("announcements.id"), nullable=True
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String(128))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )
```

- [ ] **Step 3: Create `backend/app/crud/attachment.py`**

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.attachment import Attachment


async def get(db: AsyncSession, attachment_id: int) -> Attachment | None:
    result = await db.execute(select(Attachment).where(Attachment.id == attachment_id))
    return result.scalar_one_or_none()


async def create(db: AsyncSession, *, obj_in: Attachment) -> Attachment:
    db.add(obj_in)
    await db.commit()
    await db.refresh(obj_in)
    return obj_in
```

- [ ] **Step 4: Create `backend/app/services/file_storage.py`**

```python
import mimetypes
import uuid
from datetime import datetime
from pathlib import Path
from fastapi import HTTPException, UploadFile
from app.core.config import settings
from app.models.attachment import Attachment

ALLOWED_EXTENSIONS = settings.allowed_extensions
MAX_FILE_SIZE = settings.max_file_size
UPLOAD_DIR = settings.upload_path


def _validate_extension(filename: str | None) -> str:
    if not filename:
        raise HTTPException(status_code=400, detail="Filename is required")
    ext = Path(filename).suffix.lstrip(".").lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file extension: {ext}")
    return ext


async def store(file: UploadFile) -> Attachment:
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large")

    ext = _validate_extension(file.filename)
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    relative_dir = Path(datetime.now().strftime("%Y/%m"))
    absolute_dir = UPLOAD_DIR / relative_dir
    absolute_dir.mkdir(parents=True, exist_ok=True)
    file_path = absolute_dir / unique_name

    with open(file_path, "wb") as f:
        f.write(content)

    return Attachment(
        file_name=file.filename,
        file_path=str(relative_dir / unique_name),
        file_size=len(content),
        mime_type=file.content_type or mimetypes.guess_type(file.filename or "")[0],
    )


def load_path(relative_path: str) -> Path:
    return UPLOAD_DIR / relative_path
```

- [ ] **Step 5: Create `backend/app/schemas/attachment.py`**

```python
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    file_path: str
    file_size: int
    mime_type: str | None
    created_at: datetime
```

- [ ] **Step 6: Create `backend/app/api/v1/files.py`**

```python
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.core.security import get_current_user
from app.crud import attachment as attachment_crud
from app.models.user import User
from app.schemas.attachment import AttachmentOut
from app.schemas.common import ApiResponse
from app.services import file_storage

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload", response_model=ApiResponse[AttachmentOut])
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attachment = await file_storage.store(file)
    db_attachment = await attachment_crud.create(db, obj_in=attachment)
    return ApiResponse(data=AttachmentOut.model_validate(db_attachment))


@router.get("/{filename}")
async def download_file(filename: str):
    file_path = file_storage.load_path(filename)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path, filename=filename)
```

- [ ] **Step 7: Update `AnnouncementService.create()` to save attachments**

```python
from app.crud import attachment as attachment_crud


async def create(db: AsyncSession, dto: AnnouncementCreate, current_user_id: int) -> Announcement:
    # ... build announcement, flush to obtain id ...
    await db.flush()

    if dto.attachment_ids:
        for attachment_id in dto.attachment_ids:
            attachment = await attachment_crud.get(db, attachment_id)
            if attachment:
                attachment.announcement_id = announcement.id
        await db.flush()

    # ... create scope / read records ...
    await db.commit()
    await db.refresh(announcement)
    return announcement
```

- [ ] **Step 8: Test upload**

```bash
curl -X POST http://localhost:8000/api/v1/files/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@test.pdf"
```

- [ ] **Step 9: Commit**

```bash
git add backend/
git commit -m "feat: file upload and download backend with type validation"
```

---

### Task 4: Attachment Upload Frontend

**Files:**
- Modify: `frontend/src/views/announcement/AnnouncementFormView.vue`
- Create: `frontend/src/api/file.js`

**Interfaces:**
- Consumes: `POST /api/files/upload`

- [ ] **Step 1: Create `frontend/src/api/file.js`**

```javascript
import request from './request.js';
export const uploadFile = (formData) => request.post('/files/upload', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
});
```

- [ ] **Step 2: Add `el-upload` to announcement form**

```vue
<el-upload
  action="#"
  :http-request="handleUpload"
  :on-remove="handleRemove"
  :file-list="fileList"
  multiple
>
  <el-button>点击上传</el-button>
</el-upload>
```

`handleUpload`: call `uploadFile(formData)`, on success add to `attachmentList`.

- [ ] **Step 3: Show attachments in detail view**

In `AnnouncementDetailView.vue`, render attachment list with download links (`/api/files/{filename}`).

- [ ] **Step 4: Commit**

```bash
git add frontend/src/
git commit -m "feat: attachment upload and display frontend"
```

---

### Task 5: Cover Image Upload

**Files:**
- Modify: `frontend/src/views/announcement/AnnouncementFormView.vue`
- Modify: `frontend/src/views/announcement/AnnouncementListView.vue`

**Interfaces:**
- Produces: Cover image field in announcement form, thumbnail in list card

- [ ] **Step 1: Add cover image upload to form**

Use `el-upload` with `list-type="picture-card"`, limit 1. Upload to same `/api/files/upload` endpoint. Store returned path in `form.coverImage`.

- [ ] **Step 2: Display cover image in list**

In `AnnouncementListView.vue`, add `el-image` column or card layout with cover image.

- [ ] **Step 3: Commit**

```bash
git add frontend/src/
git commit -m "feat: cover image upload and display"
```

---

### Task 6: Directed Push Backend

**Files:**
- Create: `backend/app/models/announcement_scope.py`
- Create: `backend/app/crud/announcement_scope.py`
- Modify: `backend/app/services/announcement.py`
- Modify: `backend/app/api/v1/announcements.py`

**Interfaces:**
- Produces: `scope_type` (ALL/DEPARTMENT) + `department_ids` stored in `announcement_scope`

- [ ] **Step 1: Create `backend/app/models/announcement_scope.py`**

```python
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base_class import Base


class AnnouncementScope(Base):
    __tablename__ = "announcement_scopes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    announcement_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("announcements.id"), nullable=False
    )
    department_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("departments.id"), nullable=False
    )
```

- [ ] **Step 2: Create `backend/app/crud/announcement_scope.py`**

```python
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.announcement_scope import AnnouncementScope


async def create_multi(
    db: AsyncSession, announcement_id: int, department_ids: list[int]
) -> None:
    for department_id in department_ids:
        db.add(AnnouncementScope(
            announcement_id=announcement_id, department_id=department_id
        ))
    await db.flush()


async def get_department_ids_by_announcement(
    db: AsyncSession, announcement_id: int
) -> list[int]:
    stmt = select(AnnouncementScope.department_id).where(
        AnnouncementScope.announcement_id == announcement_id
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def delete_by_announcement(db: AsyncSession, announcement_id: int) -> None:
    await db.execute(
        delete(AnnouncementScope).where(
            AnnouncementScope.announcement_id == announcement_id
        )
    )
```

- [ ] **Step 3: Update `backend/app/services/announcement.py`**

```python
from app.crud import announcement_scope as scope_crud
from app.crud import read_record as read_record_crud
from app.crud import user as user_crud
from app.models.read_record import ReadRecord
from app.schemas.announcement import ScopeType


async def create(db: AsyncSession, dto: AnnouncementCreate, current_user_id: int) -> Announcement:
    # ... create announcement and flush ...
    await db.flush()

    if dto.scope_type == ScopeType.DEPARTMENT and dto.department_ids:
        await scope_crud.create_multi(db, announcement.id, dto.department_ids)
        target_users = await user_crud.get_active_by_department_ids(
            db, dto.department_ids
        )
    else:
        target_users = await user_crud.get_active(db)

    read_records = [
        ReadRecord(
            announcement_id=announcement.id,
            user_id=user.id,
            read_status="UNREAD",
        )
        for user in target_users
    ]
    db.add_all(read_records)
    await db.commit()
    await db.refresh(announcement)
    return announcement
```

- [ ] **Step 4: Update `backend/app/api/v1/announcements.py` detail endpoint**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.core.security import get_current_user
from app.crud import announcement as announcement_crud
from app.crud import announcement_scope as scope_crud
from app.models.user import User
from app.schemas.announcement import AnnouncementOut, ScopeType
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/announcements", tags=["announcements"])


@router.get("/{announcement_id}", response_model=ApiResponse[AnnouncementOut])
async def get_announcement(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcement = await announcement_crud.get(db, announcement_id)
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")

    if announcement.scope_type == ScopeType.DEPARTMENT:
        allowed_departments = await scope_crud.get_department_ids_by_announcement(
            db, announcement_id
        )
        if current_user.department_id not in allowed_departments:
            raise HTTPException(status_code=403, detail="Not in target scope")

    return ApiResponse(data=AnnouncementOut.model_validate(announcement))
```

- [ ] **Step 5: Test directed push**

Create announcement with scopeType=DEPARTMENT and departmentIds=[2]. Login as user in department 2: can see. Login as user in other department: cannot see.

- [ ] **Step 6: Commit**

```bash
git add backend/
git commit -m "feat: directed push by department with scope validation"
```

---

### Task 7: Directed Push Frontend

**Files:**
- Create: `frontend/src/components/DepartmentTreeSelect.vue`
- Modify: `frontend/src/views/announcement/AnnouncementFormView.vue`

**Interfaces:**
- Consumes: `GET /api/departments/tree`
- Produces: Tree selector for department push scope

- [ ] **Step 1: Create `DepartmentTreeSelect.vue`**

Wrap `el-tree` with `show-checkbox`, `node-key="id"`, `:props="{label: 'name', children: 'children'}"`. Emit `check-change` with selected node IDs.

- [ ] **Step 2: Update announcement form**

Add `el-radio-group` for scopeType (ALL/DEPARTMENT). When DEPARTMENT selected, show `DepartmentTreeSelect`. On submit, include `departmentIds` in payload.

- [ ] **Step 3: Commit**

```bash
git add frontend/src/
git commit -m "feat: department tree selector for directed push"
```

---

### Task 8: Read Status Tracking Backend

**Files:**
- Modify: `backend/app/crud/read_record.py`
- Create: `backend/app/schemas/read_statistics.py`
- Create: `backend/app/schemas/read_record.py`
- Modify: `backend/app/api/v1/read_records.py`

**Interfaces:**
- Produces: `GET /api/v1/read-records/statistics?announcementId=1`, `GET /api/v1/read-records/unread-users?announcementId=1`

- [ ] **Step 1: Add query methods to `backend/app/crud/read_record.py`**

```python
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User


async def count_by_announcement(db: AsyncSession, announcement_id: int) -> int:
    stmt = select(func.count()).where(ReadRecord.announcement_id == announcement_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def count_by_announcement_and_status(
    db: AsyncSession, announcement_id: int, status: str
) -> int:
    stmt = select(func.count()).where(
        and_(
            ReadRecord.announcement_id == announcement_id,
            ReadRecord.read_status == status,
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_unread_users(db: AsyncSession, announcement_id: int):
    stmt = (
        select(
            User.id,
            User.username,
            User.real_name,
            Department.name.label("department_name"),
        )
        .join(Department, User.department_id == Department.id)
        .where(User.status == 1)
        .where(
            User.id.in_(
                select(ReadRecord.user_id).where(
                    and_(
                        ReadRecord.announcement_id == announcement_id,
                        ReadRecord.read_status == "UNREAD",
                    )
                )
            )
        )
    )
    result = await db.execute(stmt)
    return result.mappings().all()
```

- [ ] **Step 2: Create `backend/app/schemas/read_statistics.py`**

```python
from pydantic import BaseModel


class ReadStatisticsOut(BaseModel):
    total: int
    read: int
    unread: int
    read_rate: float
```

- [ ] **Step 3: Create `backend/app/schemas/read_record.py`**

```python
from pydantic import BaseModel


class UnreadUserOut(BaseModel):
    id: int
    username: str
    real_name: str | None
    department_name: str | None
```

- [ ] **Step 4: Update `backend/app/api/v1/read_records.py`**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.core.security import require_roles
from app.crud import read_record as read_record_crud
from app.schemas.common import ApiResponse
from app.schemas.read_record import UnreadUserOut
from app.schemas.read_statistics import ReadStatisticsOut

router = APIRouter(prefix="/read-records", tags=["read-records"])


@router.get("/statistics", response_model=ApiResponse[ReadStatisticsOut])
async def statistics(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(["DEPT_ADMIN", "SYS_ADMIN"])),
):
    total = await read_record_crud.count_by_announcement(db, announcement_id)
    read = await read_record_crud.count_by_announcement_and_status(
        db, announcement_id, "READ"
    )
    unread = total - read
    read_rate = read / total if total else 0.0
    return ApiResponse(
        data=ReadStatisticsOut(total=total, read=read, unread=unread, read_rate=read_rate)
    )


@router.get("/unread-users", response_model=ApiResponse[list[UnreadUserOut]])
async def unread_users(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(["DEPT_ADMIN", "SYS_ADMIN"])),
):
    rows = await read_record_crud.get_unread_users(db, announcement_id)
    return ApiResponse(data=[UnreadUserOut.model_validate(row) for row in rows])
```

- [ ] **Step 5: Test statistics**

```bash
curl "http://localhost:8000/api/v1/read-records/statistics?announcementId=1" -H "Authorization: Bearer <token>"
```

- [ ] **Step 6: Commit**

```bash
git add backend/
git commit -m "feat: read statistics and unread user list backend"
```

---

### Task 9: Unread Popup Reminder

**Files:**
- Modify: `backend/app/crud/announcement.py`
- Modify: `backend/app/api/v1/announcements.py`
- Create: `frontend/src/views/announcement/components/UnreadPopup.vue`
- Modify: `frontend/src/App.vue`

**Interfaces:**
- Produces: `GET /api/v1/announcements/unread-popup` → `{unreadCount, announcements[]}`, login popup dialog

- [ ] **Step 1: Add query method to `backend/app/crud/announcement.py`**

```python
from sqlalchemy import select, func, and_, or_, case
from app.models.announcement import Announcement
from app.models.announcement_scope import AnnouncementScope
from app.models.read_record import ReadRecord


async def get_unread_popup(
    db: AsyncSession, user_id: int, department_id: int, limit: int = 5
) -> list[Announcement]:
    scope_subquery = (
        select(AnnouncementScope.announcement_id)
        .where(AnnouncementScope.department_id == department_id)
        .subquery()
    )
    read_subquery = (
        select(ReadRecord.announcement_id)
        .where(
            and_(
                ReadRecord.user_id == user_id,
                ReadRecord.read_status == "READ",
            )
        )
        .subquery()
    )
    priority_order = case(
        (Announcement.priority == "URGENT", 0),
        (Announcement.priority == "TOP", 1),
        else_=2,
    )
    stmt = (
        select(Announcement)
        .where(Announcement.status == "PUBLISHED")
        .where(Announcement.effective_date <= func.current_date())
        .where(Announcement.expiry_date >= func.current_date())
        .where(
            or_(
                Announcement.scope_type == "ALL",
                Announcement.id.in_(scope_subquery),
            )
        )
        .where(~Announcement.id.in_(read_subquery))
        .order_by(priority_order, Announcement.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()
```

- [ ] **Step 2: Add endpoint in `backend/app/api/v1/announcements.py`**

```python
from app.crud import announcement as announcement_crud
from app.schemas.unread_popup import AnnouncementBriefOut, UnreadPopupOut


@router.get("/unread-popup", response_model=ApiResponse[UnreadPopupOut])
async def unread_popup(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = await announcement_crud.get_unread_popup(
        db, current_user.id, current_user.department_id
    )
    return ApiResponse(
        data=UnreadPopupOut(
            unread_count=len(rows),
            announcements=[AnnouncementBriefOut.model_validate(a) for a in rows],
        )
    )
```

- [ ] **Step 3: Create `UnreadPopup.vue`**

Template: `el-dialog` with list of announcement titles. Each item clickable (navigates to detail). "查看全部" button closes dialog and navigates to `/announcements`.

- [ ] **Step 4: Update `App.vue`**

Import `UnreadPopup`. On mount (if logged in), call `fetchUnreadPopup()` from announcement store. If unreadCount > 0, show popup.

- [ ] **Step 5: Test popup**

Login as user with unread announcements. Expected: Dialog appears with unread list.

- [ ] **Step 6: Commit**

```bash
git add backend/src/ frontend/src/
git commit -m "feat: unread announcement popup on login"
```

---

### Task 10: Comment Interaction Backend

**Files:**
- Create: `backend/app/models/comment.py`
- Create: `backend/app/crud/comment.py`
- Create: `backend/app/services/comment.py`
- Create: `backend/app/api/v1/comments.py`
- Create: `backend/app/schemas/comment.py`
- Modify: `backend/app/api/v1/announcements.py`

**Interfaces:**
- Produces: `POST /api/v1/comments`, `GET /api/v1/comments?announcementId=1`, `POST /api/v1/comments/{id}/like`, `POST /api/v1/announcements/{id}/toggle-comment`

- [ ] **Step 1: Create `backend/app/models/comment.py`**

```python
import datetime
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    announcement_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("announcements.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("comments.id"), nullable=True
    )
    like_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )

    replies: Mapped[list["Comment"]] = relationship("Comment", back_populates="parent")
    parent: Mapped[Optional["Comment"]] = relationship(
        "Comment", back_populates="replies", remote_side=[id]
    )
```

- [ ] **Step 2: Create `backend/app/crud/comment.py`**

```python
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.comment import Comment


async def get(db: AsyncSession, comment_id: int) -> Comment | None:
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    return result.scalar_one_or_none()


async def create(db: AsyncSession, *, obj_in: Comment) -> Comment:
    db.add(obj_in)
    await db.commit()
    await db.refresh(obj_in)
    return obj_in


async def list_top_by_announcement(
    db: AsyncSession, announcement_id: int
) -> list[Comment]:
    stmt = (
        select(Comment)
        .where(Comment.announcement_id == announcement_id)
        .where(Comment.status == 1)
        .where(Comment.parent_id.is_(None))
        .order_by(Comment.created_at.desc())
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def list_replies(db: AsyncSession, parent_id: int) -> list[Comment]:
    stmt = (
        select(Comment)
        .where(Comment.parent_id == parent_id)
        .where(Comment.status == 1)
        .order_by(Comment.created_at.asc())
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def increment_like(db: AsyncSession, comment_id: int) -> None:
    await db.execute(
        update(Comment)
        .where(Comment.id == comment_id)
        .values(like_count=Comment.like_count + 1)
    )
    await db.commit()
```

- [ ] **Step 3: Create `backend/app/schemas/comment.py`**

```python
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class CommentCreate(BaseModel):
    announcement_id: int
    content: str
    parent_id: int | None = None


class CommentUserOut(BaseModel):
    id: int
    username: str
    real_name: str | None


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    announcement_id: int
    content: str
    parent_id: int | None
    like_count: int
    status: int
    created_at: datetime
    user: CommentUserOut | None = None
    replies: list["CommentOut"] = []
```

- [ ] **Step 4: Create `backend/app/services/comment.py`**

```python
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud import comment as comment_crud
from app.crud import user as user_crud
from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentOut


async def create(db: AsyncSession, dto: CommentCreate, user_id: int) -> Comment:
    comment = Comment(
        announcement_id=dto.announcement_id,
        user_id=user_id,
        content=dto.content,
        parent_id=dto.parent_id,
    )
    return await comment_crud.create(db, obj_in=comment)


async def build_tree(db: AsyncSession, announcement_id: int) -> list[CommentOut]:
    tops = await comment_crud.list_top_by_announcement(db, announcement_id)
    result = []
    for top in tops:
        user = await user_crud.get(db, top.user_id)
        replies = await comment_crud.list_replies(db, top.id)
        reply_outs = []
        for reply in replies:
            reply_user = await user_crud.get(db, reply.user_id)
            reply_outs.append(CommentOut.model_validate(reply, from_attributes=True).model_copy(
                update={"user": reply_user}
            ))
        top_out = CommentOut.model_validate(top, from_attributes=True).model_copy(
            update={"user": user, "replies": reply_outs}
        )
        result.append(top_out)
    return result


async def like(db: AsyncSession, comment_id: int) -> None:
    comment = await comment_crud.get(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    await comment_crud.increment_like(db, comment_id)
```

- [ ] **Step 5: Create `backend/app/api/v1/comments.py`**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentOut
from app.schemas.common import ApiResponse
from app.services import comment as comment_service

router = APIRouter(prefix="/comments", tags=["comments"])


@router.post("", response_model=ApiResponse[CommentOut])
async def create_comment(
    dto: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcement = await announcement_crud.get(db, dto.announcement_id)
    if not announcement or not announcement.is_comment_enabled:
        raise HTTPException(status_code=400, detail="Comments are disabled")
    comment = await comment_service.create(db, dto, current_user.id)
    return ApiResponse(data=CommentOut.model_validate(comment, from_attributes=True))


@router.get("", response_model=ApiResponse[list[CommentOut]])
async def list_comments(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
):
    return ApiResponse(data=await comment_service.build_tree(db, announcement_id))


@router.post("/{comment_id}/like", response_model=ApiResponse[None])
async def like_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await comment_service.like(db, comment_id)
    return ApiResponse(data=None)
```

- [ ] **Step 6: Add toggle comment endpoint to `backend/app/api/v1/announcements.py`**

```python
from app.core.security import require_roles


@router.post("/{announcement_id}/toggle-comment", response_model=ApiResponse[None])
async def toggle_comment(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(["DEPT_ADMIN", "SYS_ADMIN"])),
):
    announcement = await announcement_crud.get(db, announcement_id)
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    announcement.is_comment_enabled = not announcement.is_comment_enabled
    await db.commit()
    return ApiResponse(data=None)
```

- [ ] **Step 7: Test comments**

Post comment, reply to comment, like comment. Verify tree structure.

- [ ] **Step 8: Commit**

```bash
git add backend/
git commit -m "feat: comment system with replies, likes, and admin toggle"
```

---

### Task 11: Comment Interaction Frontend

**Files:**
- Create: `frontend/src/api/comment.js`
- Create: `frontend/src/views/announcement/components/CommentSection.vue`
- Modify: `frontend/src/views/announcement/AnnouncementDetailView.vue`

**Interfaces:**
- Consumes: Comment APIs

- [ ] **Step 1: Create `frontend/src/api/comment.js`**

```javascript
import request from './request.js';
export const getComments = (announcementId) => request.get('/comments', { params: { announcementId } });
export const createComment = (data) => request.post('/comments', data);
export const likeComment = (id) => request.post(`/comments/${id}/like`);
export const toggleComment = (announcementId) => request.post(`/announcements/${announcementId}/toggle-comment`);
```

- [ ] **Step 2: Create `CommentSection.vue`**

Template: Comment list (nested for replies), `el-input` for new comment, "回复" button for replies, like button with count. Admin sees "关闭评论" switch.

Script: `loadComments()`, `handleSubmit()`, `handleReply()`, `handleLike()`, `handleToggle()`.

- [ ] **Step 3: Update `AnnouncementDetailView.vue`**

Add `CommentSection` at bottom, pass `announcementId` and `isCommentEnabled`.

- [ ] **Step 4: Commit**

```bash
git add frontend/src/
git commit -m "feat: comment section frontend with replies and likes"
```

---

### Task 12: Search and Filter Backend

**Files:**
- Modify: `backend/app/crud/announcement.py`
- Modify: `backend/app/services/announcement.py`
- Modify: `backend/app/api/v1/announcements.py`

**Interfaces:**
- Produces: `GET /api/v1/announcements?keyword=&categoryId=&startDate=&endDate=&page=&size`

- [ ] **Step 1: Add search query to `backend/app/crud/announcement.py`**

```python
from datetime import datetime
from sqlalchemy import and_, func, or_, case
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.announcement import Announcement


async def search(
    db: AsyncSession,
    *,
    keyword: str | None = None,
    category_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    status: str = "PUBLISHED",
    skip: int = 0,
    limit: int = 20,
) -> tuple[int, list[Announcement]]:
    priority_order = case(
        (Announcement.priority == "URGENT", 0),
        (Announcement.priority == "TOP", 1),
        else_=2,
    )
    conditions = [Announcement.status == status]

    if keyword:
        conditions.append(
            or_(
                Announcement.title.ilike(f"%{keyword}%"),
                Announcement.content.ilike(f"%{keyword}%"),
            )
        )
    if category_id:
        conditions.append(Announcement.category_id == category_id)
    if start_date:
        conditions.append(Announcement.created_at >= start_date)
    if end_date:
        conditions.append(Announcement.created_at <= end_date)

    where_clause = and_(*conditions)

    count_stmt = select(func.count()).select_from(Announcement).where(where_clause)
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = (
        select(Announcement)
        .where(where_clause)
        .order_by(priority_order, Announcement.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return total, result.scalars().all()
```

- [ ] **Step 2: Update `backend/app/api/v1/announcements.py` list endpoint**

```python
from datetime import datetime
from fastapi import Query


@router.get("", response_model=ApiResponse[dict])
async def list_announcements(
    keyword: str | None = None,
    category_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    status: str = "PUBLISHED",
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skip = (page - 1) * size
    total, items = await announcement_crud.search(
        db,
        keyword=keyword,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
        status=status,
        skip=skip,
        limit=size,
    )
    return ApiResponse(
        data={
            "total": total,
            "items": [AnnouncementOut.model_validate(a) for a in items],
        }
    )
```

- [ ] **Step 3: Test search**

```bash
curl "http://localhost:8000/api/v1/announcements?keyword=制度&categoryId=1&startDate=2026-08-01T00:00:00" -H "Authorization: Bearer <token>"
```

- [ ] **Step 4: Commit**

```bash
git add backend/
git commit -m "feat: announcement search and filter by keyword, category, date range"
```

---

### Task 13: Search and Filter Frontend

**Files:**
- Modify: `frontend/src/views/announcement/AnnouncementListView.vue`

**Interfaces:**
- Consumes: Search API with filters

- [ ] **Step 1: Add search bar to list view**

```vue
<el-input v-model="searchForm.keyword" placeholder="搜索标题/内容" />
<el-select v-model="searchForm.categoryId" placeholder="分类" >
  <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
</el-select>
<el-date-picker v-model="searchForm.dateRange" type="daterange" />
<el-button @click="handleSearch">搜索</el-button>
<el-button @click="handleReset">重置</el-button>
```

- [ ] **Step 2: Update `loadData()` to include search params**

```javascript
const params = {
  page: currentPage.value,
  size: pageSize.value,
  keyword: searchForm.keyword,
  categoryId: searchForm.categoryId,
  startDate: searchForm.dateRange?.[0],
  endDate: searchForm.dateRange?.[1],
};
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/
git commit -m "feat: search and filter UI with keyword, category, date range"
```

---

### Task 14: Top / Urgent Mark Backend

**Files:**
- Modify: `backend/app/models/announcement.py`
- Modify: `backend/app/schemas/announcement.py`
- Modify: `backend/app/services/announcement.py`
- Modify: `backend/app/api/v1/announcements.py`

**Interfaces:**
- Produces: `priority` field (NORMAL/URGENT/TOP), sorting by priority

- [ ] **Step 1: Ensure `priority` field exists**

Already in entity from M1. If missing, add to `backend/app/models/announcement.py`:

```python
priority: Mapped[str] = mapped_column(String(20), default="NORMAL")
```

And in `backend/app/schemas/announcement.py`:

```python
from enum import StrEnum


class Priority(StrEnum):
    NORMAL = "NORMAL"
    URGENT = "URGENT"
    TOP = "TOP"
```

- [ ] **Step 2: Update list query to sort by priority**

Order: `URGENT` (0) > `TOP` (1) > `NORMAL` (2), then `createdAt DESC`. Implemented in `AnnouncementCRUD.search()` priority_order case expression.

- [ ] **Step 3: Add toggle priority endpoint (optional)**

```python
from app.core.security import require_roles


@router.post("/{announcement_id}/priority", response_model=ApiResponse[None])
async def update_priority(
    announcement_id: int,
    priority: str,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(["DEPT_ADMIN", "SYS_ADMIN"])),
):
    if priority not in {"NORMAL", "URGENT", "TOP"}:
        raise HTTPException(status_code=400, detail="Invalid priority")
    announcement = await announcement_crud.get(db, announcement_id)
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    announcement.priority = priority
    await db.commit()
    return ApiResponse(data=None)
```

- [ ] **Step 4: Commit**

```bash
git add backend/
git commit -m "feat: announcement priority marking and sorting"
```

---

### Task 15: Top / Urgent Mark Frontend

**Files:**
- Modify: `frontend/src/views/announcement/AnnouncementListView.vue`
- Modify: `frontend/src/views/announcement/AnnouncementFormView.vue`

**Interfaces:**
- Produces: Priority badge (URGENT=red, TOP=orange, NORMAL=gray), priority radio in form

- [ ] **Step 1: Add priority selection to form**

```vue
<el-radio-group v-model="form.priority">
  <el-radio label="NORMAL">普通</el-radio>
  <el-radio label="URGENT">紧急</el-radio>
  <el-radio label="TOP">置顶</el-radio>
</el-radio-group>
```

- [ ] **Step 2: Add priority badges to list**

```vue
<el-tag :type="priorityType(row.priority)">{{ priorityLabel(row.priority) }}</el-tag>
```

`priorityType`: URGENT → 'danger', TOP → 'warning', NORMAL → 'info'.

- [ ] **Step 3: Pin TOP/URGENT announcements to top**

Sorting already handled by backend. Optionally add visual distinction (border, background).

- [ ] **Step 4: Commit**

```bash
git add frontend/src/
git commit -m "feat: priority badges and form selection for top/urgent marks"
```

---

### Task 16: Manual Archive and Archive Zone

**Files:**
- Modify: `backend/app/services/announcement.py`
- Modify: `backend/app/api/v1/announcements.py`
- Create: `frontend/src/views/announcement/AnnouncementArchiveView.vue`

**Interfaces:**
- Produces: `POST /api/v1/announcements/{id}/archive`, archive zone query

- [ ] **Step 1: Add archive endpoint**

```python
from app.core.security import require_roles


@router.post("/{announcement_id}/archive", response_model=ApiResponse[None])
async def archive_announcement(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(["DEPT_ADMIN", "SYS_ADMIN"])),
):
    announcement = await announcement_crud.get(db, announcement_id)
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    announcement.status = "ARCHIVED"
    announcement.is_comment_enabled = False
    await db.commit()
    return ApiResponse(data=None)
```

- [ ] **Step 2: Add archive zone list**

Update list endpoint to accept `status` param. Default `PUBLISHED`, can pass `ARCHIVED`. Implemented in `AnnouncementCRUD.search()` and the `list_announcements` endpoint.

- [ ] **Step 3: Create archive frontend view**

Copy list view, change API to `status=ARCHIVED`. Hide "编辑/删除" actions, show "已归档" badge.

- [ ] **Step 4: Commit**

```bash
git add backend/src/ frontend/src/
git commit -m "feat: manual archive and archive zone query"
```

---

### Task 17: Remind Unread Users Backend

**Files:**
- Create: `backend/app/models/reminder.py`
- Create: `backend/app/crud/reminder.py`
- Modify: `backend/app/api/v1/read_records.py`

**Interfaces:**
- Consumes: `ReadRecordRepository.get_unread_users()`
- Produces: `POST /api/v1/read-records/remind`

- [ ] **Step 1: Create `backend/app/models/reminder.py`**

```python
import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base_class import Base


class Reminder(Base):
    __tablename__ = "reminders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    announcement_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("announcements.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    reminder_type: Mapped[str] = mapped_column(String(50), default="SYSTEM")
    content: Mapped[str | None] = mapped_column(Text)
    sent_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )
    status: Mapped[int] = mapped_column(Integer, default=1)
```

- [ ] **Step 2: Create `backend/app/crud/reminder.py`**

```python
from datetime import datetime
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.reminder import Reminder


async def exists_since(
    db: AsyncSession, announcement_id: int, user_id: int, since: datetime
) -> bool:
    stmt = select(func.count()).where(
        and_(
            Reminder.announcement_id == announcement_id,
            Reminder.user_id == user_id,
            Reminder.sent_at >= since,
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one() > 0


async def create(db: AsyncSession, *, obj_in: Reminder) -> Reminder:
    db.add(obj_in)
    await db.commit()
    await db.refresh(obj_in)
    return obj_in
```

- [ ] **Step 3: Create `backend/app/schemas/remind.py`**

```python
from pydantic import BaseModel


class RemindRequest(BaseModel):
    announcement_id: int
    user_ids: list[int]
    content: str | None = None


class RemindResult(BaseModel):
    sent_count: int
```

- [ ] **Step 4: Add remind endpoint**

```python
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.core.security import require_roles
from app.crud import reminder as reminder_crud
from app.models.reminder import Reminder
from app.schemas.common import ApiResponse
from app.schemas.remind import RemindRequest, RemindResult


@router.post("/remind", response_model=ApiResponse[RemindResult])
async def remind(
    request: RemindRequest,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(["DEPT_ADMIN", "SYS_ADMIN"])),
):
    since = datetime.utcnow() - timedelta(days=1)
    count = 0
    for user_id in request.user_ids:
        exists = await reminder_crud.exists_since(
            db, request.announcement_id, user_id, since
        )
        if not exists:
            reminder = Reminder(
                announcement_id=request.announcement_id,
                user_id=user_id,
                reminder_type="SYSTEM",
                content=request.content,
            )
            await reminder_crud.create(db, obj_in=reminder)
            count += 1
    return ApiResponse(data=RemindResult(sent_count=count))
```

- [ ] **Step 5: Test remind**

Select unread users, send remind. Check `reminder` table.

- [ ] **Step 6: Commit**

```bash
git add backend/
git commit -m "feat: remind unread users with daily frequency limit"
```

---

### Task 18: Remind Unread Users Frontend

**Files:**
- Create: `frontend/src/api/reminder.js`
- Create: `frontend/src/views/announcement/components/ReadStatistics.vue`
- Modify: `frontend/src/views/announcement/AnnouncementDetailView.vue`

**Interfaces:**
- Consumes: Statistics and unread users APIs, remind API

- [ ] **Step 1: Create `ReadStatistics.vue`**

Template: `el-dialog` with tabs. Tab 1 "阅读统计": read rate progress bar, total/read/unread counts. Tab 2 "未读名单": `el-table` with checkboxes, "催读" button.

Script: `loadStatistics()`, `loadUnreadUsers()`, `handleRemind()` (calls API with selected userIds).

- [ ] **Step 2: Add trigger button in detail view**

Admin/发布者 sees "阅读统计" button. Click opens `ReadStatistics` dialog.

- [ ] **Step 3: Commit**

```bash
git add frontend/src/
git commit -m "feat: read statistics and remind dialog frontend"
```

---

## M2 Self-Review Checklist

- [ ] Spec coverage: All M2 features (rich text, attachments, cover image, directed push, read tracking, popup, comments, search, priority, archive, remind) have tasks.
- [ ] No placeholders: Every task has concrete file paths and code patterns.
- [ ] Type consistency: Schemas use same field names as M1. Enum values match database.
- [ ] Security: File upload validates extension. Comments check `isCommentEnabled`. Remind checks data permission.

---

**Plan saved. Ready for execution.**
