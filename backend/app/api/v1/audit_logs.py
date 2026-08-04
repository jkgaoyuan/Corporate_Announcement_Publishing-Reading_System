from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_role
from app.crud.audit_log import audit_log_crud
from app.schemas.audit_log import AuditLogResponse
from app.schemas.common import ApiResponse

router = APIRouter()


@router.get("", response_model=ApiResponse[dict])
async def list_audit_logs(
    module: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    page: int = Query(0, ge=0),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role("ROLE_SYS_ADMIN")),
):
    items, total = await audit_log_crud.get_multi_filtered(
        db,
        module=module,
        start_date=start_date,
        end_date=end_date,
        skip=page * size,
        limit=size,
    )
    return ApiResponse.success({
        "items": [AuditLogResponse.model_validate(item) for item in items],
        "total": total,
        "page": page,
        "size": size,
    })
