from pydantic import BaseModel, ConfigDict


class RoleBase(BaseModel):
    name: str
    code: str
    description: str = ""
    status: int = 1


class RoleCreate(RoleBase):
    pass


class RoleOut(RoleBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
