from typing import List, Optional, Tuple
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.announcement import Announcement
from app.schemas.announcement import AnnouncementCreate, AnnouncementUpdate


class CRUDAnnouncement(CRUDBase[Announcement, AnnouncementCreate, AnnouncementUpdate]):
    async def get_published(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 10
    ) -> Tuple[List[Announcement], int]:
        count_stmt = select(func.count()).select_from(Announcement).where(Announcement.status == "PUBLISHED")
        count_result = await db.execute(count_stmt)
        total = count_result.scalar()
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
