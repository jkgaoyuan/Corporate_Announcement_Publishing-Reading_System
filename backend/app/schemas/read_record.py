from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class ReadRecordBase(BaseModel):
    announcement_id: int
    user_id: int
    read_status: str = "UNREAD"
    read_time: Optional[datetime] = None


class ReadRecordCreate(ReadRecordBase):
    pass


class ReadRecordUpdate(BaseModel):
    read_status: Optional[str] = None
    read_time: Optional[datetime] = None


class ReadRecordOut(ReadRecordBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
