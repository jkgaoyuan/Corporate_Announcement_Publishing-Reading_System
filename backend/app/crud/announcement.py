from datetime import date, timezone
from typing import List, Optional, Tuple
from sqlalchemy import select, desc, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.announcement import Announcement
from app.schemas.announcement import AnnouncementCreate, AnnouncementUpdate


class CRUDAnnouncement(CRUDBase[Announcement, AnnouncementCreate, AnnouncementUpdate]):
    async def get_published(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 10,
        keyword: Optional[str] = None,
        category_id: Optional[int] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Tuple[List[Announcement], int]:
        base_stmt = select(Announcement)
        count_stmt = select(func.count()).select_from(Announcement)

        filters = [Announcement.status == (status or "PUBLISHED")]
        if keyword:
            filters.append(
                or_(
                    Announcement.title.ilike(f"%{keyword}%"),
                    Announcement.content.ilike(f"%{keyword}%"),
                )
            )
        if category_id is not None:
            filters.append(Announcement.category_id == category_id)
        if priority:
            filters.append(Announcement.priority == priority)
        if start_date is not None:
            filters.append(func.date(Announcement.created_at) >= start_date)
        if end_date is not None:
            filters.append(func.date(Announcement.created_at) <= end_date)

        for f in filters:
            base_stmt = base_stmt.where(f)
            count_stmt = count_stmt.where(f)

        count_result = await db.execute(count_stmt)
        total = count_result.scalar()

        from sqlalchemy import case

        priority_order = case(
            (Announcement.priority == "TOP", 0),
            (Announcement.priority == "URGENT", 1),
            else_=2,
        )

        result = await db.execute(
            base_stmt.order_by(priority_order, desc(Announcement.created_at)).offset(skip).limit(limit)
        )
        return result.scalars().all(), total

    async def get_latest(
        self, db: AsyncSession, *, limit: int = 5
    ) -> List[Announcement]:
        result = await db.execute(
            select(Announcement)
            .where(Announcement.status == "PUBLISHED")
            .order_by(desc(Announcement.created_at))
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_category(
        self, db: AsyncSession, *, category_id: int
    ) -> List[Announcement]:
        result = await db.execute(
            select(Announcement).where(Announcement.category_id == category_id)
        )
        return result.scalars().all()

    async def get_unread_popup_for_user(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        limit: int = 5,
    ) -> List[Announcement]:
        from app.models.read_record import ReadRecord
        from datetime import datetime

        now = datetime.now(timezone.utc)
        stmt = (
            select(Announcement)
            .join(ReadRecord, ReadRecord.announcement_id == Announcement.id)
            .where(
                Announcement.status == "PUBLISHED",
                ReadRecord.user_id == user_id,
                ReadRecord.read_status == "UNREAD",
                Announcement.effective_date <= now,
            )
            .order_by(desc(Announcement.created_at))
            .limit(limit)
        )
        result = await db.execute(stmt)
        return result.scalars().all()

    async def find_expired(
        self, db: AsyncSession, *, expiry_before: date
    ) -> List[Announcement]:
        result = await db.execute(
            select(Announcement)
            .where(Announcement.status == "PUBLISHED")
            .where(Announcement.expiry_date < expiry_before)
        )
        return result.scalars().all()


announcement_crud = CRUDAnnouncement(Announcement)
