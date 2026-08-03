# Task 12: Basic Read Record Backend

**Goal:** Implement the read record marking endpoint so users can mark announcements as read.

**Files:**
- Create: `backend/app/services/read_record_service.py`
- Create: `backend/app/api/v1/read_records.py`
- Modify: `backend/app/api/v1/router.py`

**Key Implementation Details:**

1. `services/read_record_service.py`:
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

2. `api/v1/read_records.py`:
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

3. `router.py`: Mount read_records router at `/read-records`.

**Verification:**
1. Start server
2. `curl -X POST http://localhost:8000/api/read-records/1/read -H "Authorization: Bearer <token>"`
3. Expected: `{"code":200,"message":"success","data":{"id":1,...,"read_status":"READ"}}`

**Commit:** `git add backend/ && git commit -m "feat: basic read record mark-as-read backend"`

**Full plan reference:** `docs/superpowers/plans/2026-08-03-corporate-announcement-system-m1.md` Task 12 section.
