import io
from typing import List

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User


class ExcelExportService:
    async def export_read_statistics(self, db: AsyncSession, *, announcement_id: int) -> bytes:
        """Export read statistics for a given announcement as Excel bytes."""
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

        wb = Workbook()
        ws = wb.active
        ws.title = "阅读统计"

        headers = ["用户姓名", "部门", "阅读状态", "阅读时间"]
        ws.append(headers)

        # Header style
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal="center")

        # Data rows
        for row in rows:
            ws.append([
                row.real_name or "",
                row.department_name or "",
                row.read_status or "",
                row.read_time.strftime("%Y-%m-%d %H:%M:%S") if row.read_time else "",
            ])

        # Auto column width
        for col_idx in range(1, len(headers) + 1):
            max_length = 0
            column = get_column_letter(col_idx)
            for cell in ws[column]:
                try:
                    length = len(str(cell.value))
                    if length > max_length:
                        max_length = length
                except Exception:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.read()


excel_export_service = ExcelExportService()
