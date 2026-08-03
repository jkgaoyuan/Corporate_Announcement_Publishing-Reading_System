from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    async def get_active_ordered(self, db: AsyncSession) -> List[Category]:
        result = await db.execute(
            select(Category).where(Category.status == 1).order_by(Category.sort_order)
        )
        return result.scalars().all()

    async def get_by_code(self, db: AsyncSession, *, code: str) -> Optional[Category]:
        result = await db.execute(select(Category).where(Category.code == code))
        return result.scalar_one_or_none()


category_crud = CRUDCategory(Category)
