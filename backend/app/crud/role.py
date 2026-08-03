from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.role import Role
from app.schemas.role import RoleCreate


class CRUDRole(CRUDBase[Role, RoleCreate, RoleCreate]):
    async def get_by_code(self, db: AsyncSession, *, code: str) -> Optional[Role]:
        result = await db.execute(select(Role).where(Role.code == code))
        return result.scalar_one_or_none()


role_crud = CRUDRole(Role)
