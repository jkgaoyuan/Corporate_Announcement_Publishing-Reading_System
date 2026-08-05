from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    parent_id: Optional[int] = None


class CommentCreate(CommentBase):
    pass


class CommentUpdate(BaseModel):
    content: Optional[str] = Field(None, max_length=2000)


class CommentOut(CommentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    announcement_id: int
    user_id: int
    user_real_name: Optional[str] = None
    like_count: int = 0
    is_liked: bool = False
    created_at: datetime
    replies: List["CommentOut"] = []


class CommentListOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    announcement_id: int
    user_id: int
    user_real_name: Optional[str] = None
    content: str
    parent_id: Optional[int] = None
    like_count: int = 0
    created_at: datetime
