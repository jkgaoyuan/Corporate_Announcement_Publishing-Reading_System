from typing import List
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate


class CRUDComment(CRUDBase[Comment, CommentCreate, CommentUpdate]):
    async def get_by_announcement(
        self, db: AsyncSession, *, announcement_id: int
    ) -> List[Comment]:
        result = await db.execute(
            select(Comment)
            .where(Comment.announcement_id == announcement_id)
            .order_by(desc(Comment.created_at))
        )
        return result.scalars().all()

    async def get_replies(
        self, db: AsyncSession, *, parent_id: int
    ) -> List[Comment]:
        result = await db.execute(
            select(Comment)
            .where(Comment.parent_id == parent_id)
            .order_by(Comment.created_at)
        )
        return result.scalars().all()


comment_crud = CRUDComment(Comment)
