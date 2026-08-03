from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.announcement import AnnouncementCreate, AnnouncementListOut, AnnouncementOut
from app.schemas.common import ApiResponse
from app.services.announcement_service import announcement_service

router = APIRouter()


@router.post("", response_model=ApiResponse[AnnouncementOut])
async def create_announcement(
    request: AnnouncementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_DEPT_ADMIN", "ROLE_SYS_ADMIN")),
):
    announcement = await announcement_service.create(db, obj_in=request, current_user=current_user)
    return ApiResponse.success(announcement)


@router.get("", response_model=ApiResponse[dict])
async def list_announcements(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcements, total = await announcement_service.find_published(db, skip=skip, limit=limit)
    return ApiResponse.success({
        "items": announcements,
        "total": total,
        "skip": skip,
        "limit": limit,
    })


@router.get("/{id}", response_model=ApiResponse[AnnouncementOut])
async def get_announcement(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcement = await announcement_service.get_by_id(db, id=id)
    return ApiResponse.success(announcement)
