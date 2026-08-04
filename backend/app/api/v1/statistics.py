from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_role
from app.schemas.common import ApiResponse
from app.schemas.statistics import StatisticsDashboardResponse
from app.services.statistics_service import statistics_service

router = APIRouter()


@router.get("/dashboard", response_model=ApiResponse[StatisticsDashboardResponse])
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role("ROLE_DEPT_ADMIN", "ROLE_SYS_ADMIN")),
):
    stats = await statistics_service.get_dashboard(db)
    return ApiResponse.success(stats)
