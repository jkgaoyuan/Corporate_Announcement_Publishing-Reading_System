from typing import Optional, List
from sqlalchemy import select, func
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

    async def count_by_announcement(
        self, db: AsyncSession, *, announcement_id: int
    ) -> tuple:
        total_result = await db.execute(
            select(func.count()).where(ReadRecord.announcement_id == announcement_id)
        )
        total = total_result.scalar()
        read_result = await db.execute(
            select(func.count()).where(
                ReadRecord.announcement_id == announcement_id,
                ReadRecord.read_status == "READ",
            )
        )
        read_count = read_result.scalar()
        return read_count, total


    async def get_unread_users(
        self, db: AsyncSession, *, announcement_id: int
    ) -> List[dict]:
        from app.models.user import User
        from app.models.department import Department

        stmt = (
            select(User, Department.name.label("department_name"))
            .join(ReadRecord, ReadRecord.user_id == User.id)
            .outerjoin(Department, User.department_id == Department.id)
            .where(
                ReadRecord.announcement_id == announcement_id,
                ReadRecord.read_status == "UNREAD",
                User.status == 1,
            )
            .order_by(User.id)
        )
        result = await db.execute(stmt)
        rows = result.all()
        return [
            {
                "id": row.User.id,
                "username": row.User.username,
                "real_name": row.User.real_name,
                "department_name": row.department_name or "",
            }
            for row in rows
        ]


read_record_crud = CRUDReadRecord(ReadRecord)
