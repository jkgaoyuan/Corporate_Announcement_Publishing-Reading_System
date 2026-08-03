from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.department import Department
from app.schemas.department import DepartmentCreate


class CRUDDepartment(CRUDBase[Department, DepartmentCreate, DepartmentCreate]):
    async def get_active_ordered(self, db: AsyncSession) -> List[Department]:
        result = await db.execute(
            select(Department).where(Department.status == 1).order_by(Department.path)
        )
        return result.scalars().all()


department_crud = CRUDDepartment(Department)
