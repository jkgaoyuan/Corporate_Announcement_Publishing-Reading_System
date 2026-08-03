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
        return db_obj


read_record_crud = CRUDReadRecord(ReadRecord)
