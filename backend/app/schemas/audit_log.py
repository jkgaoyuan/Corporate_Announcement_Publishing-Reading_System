from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AuditLogBase(BaseModel):
    user_id: Optional[int] = None
    operation: Optional[str] = None
    module: Optional[str] = None
    request_url: str
    request_method: str
    ip: Optional[str] = None
    params: Optional[str] = None
    result: Optional[str] = None
    duration: int


class AuditLogCreate(AuditLogBase):
    pass


class AuditLogResponse(AuditLogBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
