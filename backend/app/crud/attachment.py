from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.attachment import Attachment
from app.schemas.attachment import AttachmentCreate, AttachmentUpdate


class CRUDAttachment(CRUDBase[Attachment, AttachmentCreate, AttachmentUpdate]):
    async def get_by_announcement(
        self, db: AsyncSession, *, announcement_id: int
    ) -> List[Attachment]:
        result = await db.execute(
            select(Attachment).where(Attachment.announcement_id == announcement_id)
        )
        return result.scalars().all()


attachment_crud = CRUDAttachment(Attachment)
