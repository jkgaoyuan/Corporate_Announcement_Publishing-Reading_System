from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.read_record import ReadRecordOut
from app.services.read_record_service import read_record_service
from app.crud.read_record import read_record_crud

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


@router.get("/{announcement_id}/stats", response_model=ApiResponse[dict])
async def read_stats(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    read_count, total = await read_record_crud.count_by_announcement(db, announcement_id=announcement_id)
    rate = round(read_count / total * 100, 1) if total > 0 else 0.0
    return ApiResponse.success({
        "read_count": read_count,
        "total_users": total,
        "read_rate": rate,
    })
