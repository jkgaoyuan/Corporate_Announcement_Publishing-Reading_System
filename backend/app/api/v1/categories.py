from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.schemas.common import ApiResponse
from app.services.category_service import category_service

router = APIRouter()


@router.get("", response_model=ApiResponse[List[CategoryOut]])
async def list_categories(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    categories = await category_service.find_all_active(db)
    return ApiResponse.success(categories)


@router.post("", response_model=ApiResponse[CategoryOut])
async def create_category(
    request: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_SYS_ADMIN")),
):
    category = await category_service.create(db, obj_in=request)
    return ApiResponse.success(category)


@router.put("/{id}", response_model=ApiResponse[CategoryOut])
async def update_category(
    id: int,
    request: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_SYS_ADMIN")),
):
    category = await category_service.update(db, id=id, obj_in=request)
    return ApiResponse.success(category)


@router.delete("/{id}", response_model=ApiResponse[None])
async def delete_category(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("ROLE_SYS_ADMIN")),
):
    await category_service.delete(db, id=id)
    return ApiResponse.success(None)
