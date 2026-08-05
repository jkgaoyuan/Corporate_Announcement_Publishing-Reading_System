from datetime import date
from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.announcement import announcement_crud
from app.crud.category import category_crud
from app.crud.read_record import read_record_crud
from app.crud.user import user_crud
from app.crud.attachment import attachment_crud
from app.models.announcement import Announcement
from app.models.user import User
from app.schemas.announcement import AnnouncementCreate, AnnouncementOut, AnnouncementListOut, AnnouncementUpdate
from app.schemas.attachment import AttachmentListOut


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
    ) -> Tuple[List[AnnouncementListOut], int]:
        announcements, total = await announcement_crud.get_published(
            db,
            skip=skip,
            limit=limit,
            keyword=keyword,
            category_id=category_id,
            priority=priority,
            status=status,
            start_date=start_date,
            end_date=end_date,
        )
        return [await self._to_list_out(db, ann) for ann in announcements], total

    async def get_latest(
        self, db: AsyncSession, *, limit: int = 5
    ) -> List[AnnouncementListOut]:
        announcements = await announcement_crud.get_latest(db, limit=limit)
        return [await self._to_list_out(db, ann) for ann in announcements]

    async def get_unread_popup(
        self, db: AsyncSession, *, user_id: int, limit: int = 5
    ) -> List[AnnouncementListOut]:
        announcements = await announcement_crud.get_unread_popup_for_user(
            db, user_id=user_id, limit=limit
        )
        return [await self._to_list_out(db, ann) for ann in announcements]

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

    async def update(
        self, db: AsyncSession, *, id: int, obj_in: AnnouncementUpdate, current_user: User
    ) -> AnnouncementOut:
        announcement = await announcement_crud.get(db, id)
        if not announcement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Announcement not found",
            )
        if (
            current_user.id != announcement.publisher_id
            and not any(r.code in ("ROLE_SYS_ADMIN", "ROLE_DEPT_ADMIN") for r in current_user.roles)
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(announcement, field, value)
        db.add(announcement)
        await db.commit()
        await db.refresh(announcement)
        return await self._to_out(db, announcement)

    async def _to_out(self, db: AsyncSession, announcement: Announcement) -> AnnouncementOut:
        category = await category_crud.get(db, id=announcement.category_id)
        publisher = await user_crud.get(db, id=announcement.publisher_id)
        attachments = await attachment_crud.get_by_announcement(db, announcement_id=announcement.id)
        data = AnnouncementOut.model_validate(announcement)
        data.category_name = category.name if category else None
        data.publisher_real_name = publisher.real_name if publisher else None
        data.attachments = [AttachmentListOut.model_validate(att) for att in attachments]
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
