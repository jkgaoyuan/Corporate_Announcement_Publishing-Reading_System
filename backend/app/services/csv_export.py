import csv
import io
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User


class CsvExportService:
    async def export_read_statistics(self, db: AsyncSession, *, announcement_id: int) -> bytes:
        result = await db.execute(
            select(
                User.real_name,
                Department.name.label("department_name"),
                ReadRecord.read_status,
                ReadRecord.read_time,
            )
            .join(User, ReadRecord.user_id == User.id)
            .outerjoin(Department, User.department_id == Department.id)
            .where(ReadRecord.announcement_id == announcement_id)
            .order_by(ReadRecord.id)
        )
        rows = result.all()

        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["用户姓名", "部门", "阅读状态", "阅读时间"])
        for row in rows:
            writer.writerow([
                row.real_name or "",
                row.department_name or "",
                row.read_status or "",
                row.read_time.strftime("%Y-%m-%d %H:%M:%S") if row.read_time else "",
            ])

        return buffer.getvalue().encode("utf-8-sig")


csv_export_service = CsvExportService()
