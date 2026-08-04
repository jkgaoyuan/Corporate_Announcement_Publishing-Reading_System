import os
import uuid
import shutil
from datetime import datetime
from typing import List
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.crud.attachment import attachment_crud
from app.crud.announcement import announcement_crud
from app.schemas.attachment import AttachmentCreate, AttachmentOut, AttachmentListOut
from app.models.user import User


class AttachmentService:
    def _get_storage_dir(self) -> str:
        now = datetime.now()
        rel_dir = f"attachments/{now.year:04d}/{now.month:02d}"
        abs_dir = os.path.join(settings.UPLOAD_DIR, rel_dir)
        os.makedirs(abs_dir, exist_ok=True)
        return rel_dir, abs_dir

    def _get_extension(self, filename: str) -> str:
        if "." in filename:
            return filename.rsplit(".", 1)[-1].lower()
        return ""

    async def upload(
        self,
        db: AsyncSession,
        *,
        announcement_id: int,
        file: UploadFile,
        current_user: User,
    ) -> AttachmentOut:
        announcement = await announcement_crud.get(db, id=announcement_id)
        if not announcement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Announcement not found",
            )

        # Check file size
        content = await file.read()
        if len(content) > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File too large",
            )

        rel_dir, abs_dir = self._get_storage_dir()
        ext = self._get_extension(file.filename or "")
        storage_filename = f"{uuid.uuid4().hex}.{ext}" if ext else uuid.uuid4().hex
        file_path = os.path.join(abs_dir, storage_filename)

        with open(file_path, "wb") as f:
            f.write(content)

        obj_in = AttachmentCreate(
            announcement_id=announcement_id,
            original_filename=file.filename or "unnamed",
            storage_filename=storage_filename,
            file_path=os.path.join(rel_dir, storage_filename),
            file_size=len(content),
            mime_type=file.content_type,
        )
        db_obj = await attachment_crud.create(db, obj_in=obj_in)
        return await self._to_out(db_obj)

    async def list_by_announcement(
        self, db: AsyncSession, *, announcement_id: int
    ) -> List[AttachmentListOut]:
        items = await attachment_crud.get_by_announcement(db, announcement_id=announcement_id)
        return [self._to_list_out(item) for item in items]

    async def download_path(self, db: AsyncSession, *, attachment_id: int) -> tuple:
        attachment = await attachment_crud.get(db, id=attachment_id)
        if not attachment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Attachment not found",
            )
        abs_path = os.path.join(settings.UPLOAD_DIR, attachment.file_path)
        if not os.path.exists(abs_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found on disk",
            )
        return abs_path, attachment.original_filename

    async def remove(
        self, db: AsyncSession, *, attachment_id: int, current_user: User
    ) -> None:
        attachment = await attachment_crud.get(db, id=attachment_id)
        if not attachment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Attachment not found",
            )
        # Only allow delete by announcement publisher or admin
        announcement = await announcement_crud.get(db, id=attachment.announcement_id)
        if (
            current_user.id != announcement.publisher_id
            and not any(r.code in ("ROLE_SYS_ADMIN", "ROLE_DEPT_ADMIN") for r in current_user.roles)
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )
        abs_path = os.path.join(settings.UPLOAD_DIR, attachment.file_path)
        if os.path.exists(abs_path):
            os.remove(abs_path)
        await attachment_crud.remove(db, id=attachment_id)

    async def _to_out(self, attachment) -> AttachmentOut:
        return AttachmentOut.model_validate(attachment)

    def _to_list_out(self, attachment) -> AttachmentListOut:
        return AttachmentListOut.model_validate(attachment)


attachment_service = AttachmentService()
