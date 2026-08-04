from typing import List
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.services.attachment_service import attachment_service

router = APIRouter()


@router.get("/{attachment_id}/download")
async def download_attachment(
    attachment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    file_path, filename = await attachment_service.download_path(db, attachment_id=attachment_id)
    return FileResponse(file_path, filename=filename)


@router.delete("/{attachment_id}", response_model=ApiResponse[dict])
async def delete_attachment(
    attachment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await attachment_service.remove(db, attachment_id=attachment_id, current_user=current_user)
    return ApiResponse.success({"deleted": True})
