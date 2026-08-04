from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AttachmentBase(BaseModel):
    original_filename: str
    file_size: int
    mime_type: Optional[str] = None


class AttachmentCreate(AttachmentBase):
    announcement_id: int
    storage_filename: str
    file_path: str


class AttachmentUpdate(BaseModel):
    original_filename: Optional[str] = None
    file_size: Optional[int] = None
    mime_type: Optional[str] = None


class AttachmentOut(AttachmentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    announcement_id: int
    storage_filename: str
    file_path: str
    created_at: datetime


class AttachmentListOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    original_filename: str
    file_size: int
    mime_type: Optional[str] = None
    created_at: datetime
