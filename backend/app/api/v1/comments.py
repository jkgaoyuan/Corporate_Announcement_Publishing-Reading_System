from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentOut
from app.schemas.common import ApiResponse
from app.services.comment_service import comment_service

router = APIRouter()


@router.post("/announcements/{announcement_id}/comments", response_model=ApiResponse[CommentOut])
async def create_comment(
    announcement_id: int,
    request: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comment = await comment_service.create(
        db, announcement_id=announcement_id, obj_in=request, current_user=current_user
    )
    return ApiResponse.success(comment)


@router.get("/announcements/{announcement_id}/comments", response_model=ApiResponse[List[CommentOut]])
async def list_comments(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comments = await comment_service.list_by_announcement(
        db, announcement_id=announcement_id, current_user=current_user
    )
    return ApiResponse.success(comments)


@router.delete("/comments/{comment_id}", response_model=ApiResponse[dict])
async def delete_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await comment_service.remove(db, comment_id=comment_id, current_user=current_user)
    return ApiResponse.success({"deleted": True})


@router.post("/comments/{comment_id}/like", response_model=ApiResponse[dict])
async def like_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await comment_service.like(db, comment_id=comment_id, current_user=current_user)
    return ApiResponse.success(result)


@router.delete("/comments/{comment_id}/like", response_model=ApiResponse[dict])
async def unlike_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await comment_service.unlike(db, comment_id=comment_id, current_user=current_user)
    return ApiResponse.success(result)
