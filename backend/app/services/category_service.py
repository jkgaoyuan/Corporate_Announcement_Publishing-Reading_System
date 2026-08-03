from typing import List
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.category import category_crud
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate


class CategoryService:
    async def find_all_active(self, db: AsyncSession) -> List[CategoryOut]:
        categories = await category_crud.get_active_ordered(db)
        return [CategoryOut.model_validate(c) for c in categories]

    async def create(self, db: AsyncSession, *, obj_in: CategoryCreate) -> CategoryOut:
        existing = await category_crud.get_by_code(db, code=obj_in.code)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category code already exists",
            )
        category = await category_crud.create(db, obj_in=obj_in)
        return CategoryOut.model_validate(category)

    async def update(self, db: AsyncSession, *, id: int, obj_in: CategoryUpdate) -> CategoryOut:
        category = await category_crud.get(db, id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        if obj_in.code:
            existing = await category_crud.get_by_code(db, code=obj_in.code)
            if existing and existing.id != id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Category code already exists",
                )
        updated = await category_crud.update(db, db_obj=category, obj_in=obj_in)
        return CategoryOut.model_validate(updated)

    async def delete(self, db: AsyncSession, *, id: int) -> None:
        category = await category_crud.get(db, id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        # For now, skip announcement count check since announcement CRUD is not yet implemented
        await category_crud.remove(db, id=id)


category_service = CategoryService()
