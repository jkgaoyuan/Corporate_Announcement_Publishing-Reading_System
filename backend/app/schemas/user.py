from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.role import RoleOut


class UserBase(BaseModel):
    username: str
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    department_id: Optional[int] = None
    status: int = 1


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    roles: List[RoleOut] = []
