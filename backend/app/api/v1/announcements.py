from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.announcement import AnnouncementCreate, AnnouncementListOut, AnnouncementOut, AnnouncementUpdate
from app.schemas.attachment import AttachmentListOut, AttachmentOut
from app.schemas.common import ApiResponse
from app.services.announcement_service import announcement_service
from app.services.attachment_service import attachment_service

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
    keyword: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    priority: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcements, total = await announcement_service.find_published(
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
    return ApiResponse.success({
        "items": announcements,
        "total": total,
        "skip": skip,
        "limit": limit,
    })


@router.put("/{id}", response_model=ApiResponse[AnnouncementOut])
async def update_announcement(
    id: int,
    request: AnnouncementUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_DEPT_ADMIN", "ROLE_SYS_ADMIN")),
):
    announcement = await announcement_service.update(db, id=id, obj_in=request, current_user=current_user)
    return ApiResponse.success(announcement)


@router.get("/latest", response_model=ApiResponse[List[AnnouncementListOut]])
async def latest_announcements(
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcements = await announcement_service.get_latest(db, limit=limit)
    return ApiResponse.success(announcements)


@router.get("/unread-popup", response_model=ApiResponse[List[AnnouncementListOut]])
async def unread_popup_announcements(
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcements = await announcement_service.get_unread_popup(
        db, user_id=current_user.id, limit=limit
    )
    return ApiResponse.success(announcements)


@router.get("/{announcement_id}/attachments", response_model=ApiResponse[List[AttachmentListOut]])
async def list_attachments(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attachments = await attachment_service.list_by_announcement(db, announcement_id=announcement_id)
    return ApiResponse.success(attachments)


@router.get("/{id}", response_model=ApiResponse[AnnouncementOut])
async def get_announcement(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    announcement = await announcement_service.get_by_id(db, id=id)
    return ApiResponse.success(announcement)


@router.post("/{announcement_id}/attachments", response_model=ApiResponse[AttachmentOut])
async def upload_attachment(
    announcement_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_DEPT_ADMIN", "ROLE_SYS_ADMIN")),
):
    attachment = await attachment_service.upload(
        db, announcement_id=announcement_id, file=file, current_user=current_user
    )
    return ApiResponse.success(attachment)
