from urllib.parse import quote

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_role
from app.services.excel_export import excel_export_service
from app.services.csv_export import csv_export_service

router = APIRouter()


@router.get("/read-statistics")
async def export_read_statistics(
    announcementId: int = Query(..., alias="announcementId", gt=0),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role("ROLE_DEPT_ADMIN", "ROLE_SYS_ADMIN")),
):
    """Export read statistics for an announcement as Excel file."""
    excel_bytes = await excel_export_service.export_read_statistics(
        db, announcement_id=announcementId
    )
    filename = "阅读统计.xlsx"
    encoded = quote(filename)
    return StreamingResponse(
        iter([excel_bytes]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded}"
        },
    )


@router.get("/read-statistics/csv")
async def export_read_statistics_csv(
    announcementId: int = Query(..., alias="announcementId", gt=0),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role("ROLE_DEPT_ADMIN", "ROLE_SYS_ADMIN")),
):
    """Export read statistics for an announcement as CSV file."""
    csv_bytes = await csv_export_service.export_read_statistics(
        db, announcement_id=announcementId
    )
    filename = "阅读统计.csv"
    encoded = quote(filename)
    return StreamingResponse(
        iter([csv_bytes]),
        media_type="text/csv; charset=utf-8-sig",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded}"
        },
    )
