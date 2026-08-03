from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.crud.role import role_crud
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.role import RoleOut

router = APIRouter()


@router.get("", response_model=ApiResponse[List[RoleOut]])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
):
    roles = await role_crud.get_multi(db, skip=skip, limit=limit)
    return ApiResponse.success([RoleOut.model_validate(role) for role in roles])
