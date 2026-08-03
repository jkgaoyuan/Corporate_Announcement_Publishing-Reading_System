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
