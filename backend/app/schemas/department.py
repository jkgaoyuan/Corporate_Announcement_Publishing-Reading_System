from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class DepartmentBase(BaseModel):
    name: str
    code: str
    parent_id: Optional[int] = None
    path: Optional[str] = None
    status: int = 1


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentOut(DepartmentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    children: List["DepartmentOut"] = []
