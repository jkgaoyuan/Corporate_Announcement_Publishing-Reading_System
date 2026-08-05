from typing import List, Dict

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.crud.department import department_crud
from app.models.department import Department
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.department import DepartmentOut

router = APIRouter()


def build_department_tree(departments: List[Department]) -> List[DepartmentOut]:
    dept_map: Dict[int, DepartmentOut] = {}
    roots: List[DepartmentOut] = []
    for dept in departments:
        dto = DepartmentOut.model_validate(dept)
        dept_map[dept.id] = dto
    for dept in departments:
        dto = dept_map[dept.id]
        if dept.parent_id is None or dept.parent_id not in dept_map:
            roots.append(dto)
        else:
            dept_map[dept.parent_id].children.append(dto)
    return roots


@router.get("/tree", response_model=ApiResponse[List[DepartmentOut]])
async def get_department_tree(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    departments = await department_crud.get_active_ordered(db)
    tree = build_department_tree(departments)
    return ApiResponse.success(tree)


@router.get("", response_model=ApiResponse[List[DepartmentOut]])
async def list_departments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    departments = await department_crud.get_active_ordered(db)
    return ApiResponse.success([DepartmentOut.model_validate(d) for d in departments])
