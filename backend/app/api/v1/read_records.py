from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.read_record import ReadRecordOut
from app.services.read_record_service import read_record_service

router = APIRouter()


@router.post("/{announcement_id}/read", response_model=ApiResponse[ReadRecordOut])
async def mark_as_read(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = await read_record_service.mark_as_read(
        db, announcement_id=announcement_id, current_user=current_user
    )
    return ApiResponse.success(ReadRecordOut.model_validate(record))
