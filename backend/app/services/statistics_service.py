from datetime import date, timedelta
from typing import List

from sqlalchemy import func, select, distinct, case, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.announcement import Announcement
from app.models.department import Department
from app.models.read_record import ReadRecord
from app.models.user import User
from app.schemas.statistics import (
    AnnouncementTrendItem,
    DepartmentReadRateItem,
    StatisticsDashboardResponse,
)


class StatisticsService:
    async def get_dashboard(self, db: AsyncSession) -> StatisticsDashboardResponse:
        total_announcements = await self._total_announcements(db)
        total_readers, avg_read_rate = await self._reader_stats(db)
        trend = await self._trend(db)
        department_rates = await self._department_rates(db)

        return StatisticsDashboardResponse(
            total_announcements=total_announcements,
            total_readers=total_readers,
            avg_read_rate=avg_read_rate,
            trend=trend,
            department_rates=department_rates,
        )

    async def _total_announcements(self, db: AsyncSession) -> int:
        result = await db.execute(
            select(func.count(Announcement.id)).where(
                Announcement.status.in_(["PUBLISHED", "ARCHIVED"])
            )
        )
        return result.scalar_one()

    async def _reader_stats(self, db: AsyncSession):
        # Total distinct readers
        readers_result = await db.execute(
            select(func.count(distinct(ReadRecord.user_id))).where(
                ReadRecord.read_status == "READ"
            )
        )
        total_readers = readers_result.scalar_one()

        # Average read rate: ratio of READ records to total records
        total_records_result = await db.execute(select(func.count(ReadRecord.id)))
        total_records = total_records_result.scalar_one()

        read_records_result = await db.execute(
            select(func.count(ReadRecord.id)).where(ReadRecord.read_status == "READ")
        )
        read_records = read_records_result.scalar_one()

        avg_read_rate = (read_records / total_records * 100) if total_records > 0 else 0.0
        return total_readers, round(avg_read_rate, 2)

    async def _trend(self, db: AsyncSession) -> List[AnnouncementTrendItem]:
        since = date.today() - timedelta(days=29)

        # Published count by date
        published_result = await db.execute(
            select(
                func.date(Announcement.created_at).label("day"),
                func.count(Announcement.id).label("published_count"),
            )
            .where(func.date(Announcement.created_at) >= since)
            .group_by(func.date(Announcement.created_at))
            .order_by(func.date(Announcement.created_at))
        )
        published_map = {row.day: row.published_count for row in published_result.all()}

        # Read count by date (based on read_time)
        read_result = await db.execute(
            select(
                func.date(ReadRecord.read_time).label("day"),
                func.count(ReadRecord.id).label("read_count"),
            )
            .where(
                and_(
                    func.date(ReadRecord.read_time) >= since,
                    ReadRecord.read_status == "READ",
                )
            )
            .group_by(func.date(ReadRecord.read_time))
            .order_by(func.date(ReadRecord.read_time))
        )
        read_map = {row.day: row.read_count for row in read_result.all()}

        # Build 30-day series
        trend = []
        for i in range(30):
            day = since + timedelta(days=i)
            trend.append(
                AnnouncementTrendItem(
                    date=day,
                    published_count=published_map.get(day.strftime("%Y-%m-%d"), 0),
                    read_count=read_map.get(day.strftime("%Y-%m-%d"), 0),
                )
            )
        return trend

    async def _department_rates(self, db: AsyncSession) -> List[DepartmentReadRateItem]:
        # Total users per department
        dept_users_result = await db.execute(
            select(
                Department.name.label("dept_name"),
                func.count(User.id).label("total_users"),
            )
            .join(User, User.department_id == Department.id)
            .where(User.status == 1)
            .group_by(Department.id, Department.name)
        )
        dept_users = {row.dept_name: row.total_users for row in dept_users_result.all()}

        # Distinct readers per department
        dept_readers_result = await db.execute(
            select(
                Department.name.label("dept_name"),
                func.count(distinct(User.id)).label("read_count"),
            )
            .join(User, User.department_id == Department.id)
            .join(ReadRecord, ReadRecord.user_id == User.id)
            .where(ReadRecord.read_status == "READ")
            .group_by(Department.id, Department.name)
        )
        dept_readers = {
            row.dept_name: row.read_count for row in dept_readers_result.all()
        }

        rates = []
        for dept_name, total in dept_users.items():
            read_count = dept_readers.get(dept_name, 0)
            read_rate = round((read_count / total * 100), 2) if total > 0 else 0.0
            rates.append(
                DepartmentReadRateItem(
                    department_name=dept_name,
                    total_users=total,
                    read_count=read_count,
                    read_rate=read_rate,
                )
            )
        return sorted(rates, key=lambda x: x.read_rate, reverse=True)


statistics_service = StatisticsService()
