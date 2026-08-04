from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.attachment import AttachmentListOut


class AnnouncementBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=256)
    content: str
    summary: Optional[str] = Field(None, max_length=512)
    cover_image: Optional[str] = Field(None, max_length=255)
    category_id: int
    priority: str = "NORMAL"
    status: str = "PUBLISHED"
    scope_type: str = "ALL"
    department_ids: Optional[List[int]] = None
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    is_comment_enabled: bool = True


class AnnouncementCreate(AnnouncementBase):
    pass


class AnnouncementUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=256)
    content: Optional[str] = None
    summary: Optional[str] = Field(None, max_length=512)
    cover_image: Optional[str] = Field(None, max_length=255)
    category_id: Optional[int] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    scope_type: Optional[str] = None
    department_ids: Optional[List[int]] = None
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    is_comment_enabled: Optional[bool] = None


class AnnouncementOut(AnnouncementBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    publisher_id: int
    view_count: int
    created_at: datetime
    updated_at: datetime
    category_name: Optional[str] = None
    publisher_real_name: Optional[str] = None
    attachments: List[AttachmentListOut] = []


class AnnouncementListOut(BaseModel):
    id: int
    title: str
    summary: Optional[str] = None
    category_id: int
    category_name: Optional[str] = None
    publisher_id: int
    publisher_real_name: Optional[str] = None
    priority: str
    status: str
    view_count: int
    created_at: datetime
