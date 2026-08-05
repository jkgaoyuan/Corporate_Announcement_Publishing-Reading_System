from typing import List
from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.comment import comment_crud
from app.crud.user import user_crud
from app.crud.announcement import announcement_crud
from app.models.comment import Comment
from app.models.comment_like import CommentLike
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentOut, CommentListOut


class CommentService:
    async def create(
        self,
        db: AsyncSession,
        *,
        announcement_id: int,
        obj_in: CommentCreate,
        current_user: User,
    ) -> CommentOut:
        announcement = await announcement_crud.get(db, id=announcement_id)
        if not announcement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Announcement not found",
            )
        if not announcement.is_comment_enabled:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Comments are disabled for this announcement",
            )

        if obj_in.parent_id:
            parent = await comment_crud.get(db, id=obj_in.parent_id)
            if not parent or parent.announcement_id != announcement_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Parent comment not found",
                )

        db_obj = Comment(
            announcement_id=announcement_id,
            user_id=current_user.id,
            content=obj_in.content,
            parent_id=obj_in.parent_id,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return await self._to_out(db, db_obj, current_user=current_user)

    async def list_by_announcement(
        self, db: AsyncSession, *, announcement_id: int, current_user: User
    ) -> List[CommentOut]:
        comments = await comment_crud.get_by_announcement(db, announcement_id=announcement_id)
        # Build tree: top-level comments + nested replies
        top_level = [c for c in comments if c.parent_id is None]
        return [await self._to_out(db, c, with_replies=True, current_user=current_user) for c in top_level]

    async def remove(
        self, db: AsyncSession, *, comment_id: int, current_user: User
    ) -> None:
        comment = await comment_crud.get(db, id=comment_id)
        if not comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comment not found",
            )
        if (
            comment.user_id != current_user.id
            and not any(r.code in ("ROLE_SYS_ADMIN", "ROLE_DEPT_ADMIN") for r in current_user.roles)
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )
        await comment_crud.remove(db, id=comment_id)

    async def like(
        self, db: AsyncSession, *, comment_id: int, current_user: User
    ) -> dict:
        comment = await comment_crud.get(db, id=comment_id)
        if not comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comment not found",
            )
        existing = await db.execute(
            select(CommentLike).where(
                CommentLike.comment_id == comment_id,
                CommentLike.user_id == current_user.id,
            )
        )
        if existing.scalar_one_or_none():
            return {"liked": True}
        like = CommentLike(comment_id=comment_id, user_id=current_user.id)
        db.add(like)
        await db.commit()
        return {"liked": True}

    async def unlike(
        self, db: AsyncSession, *, comment_id: int, current_user: User
    ) -> dict:
        comment = await comment_crud.get(db, id=comment_id)
        if not comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comment not found",
            )
        existing = await db.execute(
            select(CommentLike).where(
                CommentLike.comment_id == comment_id,
                CommentLike.user_id == current_user.id,
            )
        )
        like = existing.scalar_one_or_none()
        if like:
            await db.delete(like)
            await db.commit()
        return {"liked": False}

    async def _get_like_count(self, db: AsyncSession, comment_id: int) -> int:
        result = await db.execute(
            select(func.count()).where(CommentLike.comment_id == comment_id)
        )
        return result.scalar() or 0

    async def _is_liked(self, db: AsyncSession, comment_id: int, user_id: int) -> bool:
        result = await db.execute(
            select(CommentLike).where(
                CommentLike.comment_id == comment_id,
                CommentLike.user_id == user_id,
            )
        )
        return result.scalar_one_or_none() is not None

    async def _to_out(
        self, db: AsyncSession, comment, with_replies: bool = False, current_user: User = None
    ) -> CommentOut:
        user = await user_crud.get(db, id=comment.user_id)
        data = CommentOut.model_validate(comment)
        data.user_real_name = user.real_name if user else None
        data.like_count = await self._get_like_count(db, comment.id)
        if current_user:
            data.is_liked = await self._is_liked(db, comment.id, current_user.id)
        if with_replies:
            replies = await comment_crud.get_replies(db, parent_id=comment.id)
            data.replies = [await self._to_out(db, r, current_user=current_user) for r in replies]
        return data


comment_service = CommentService()
