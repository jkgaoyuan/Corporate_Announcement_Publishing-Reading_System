from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class AnnouncementTrendItem(BaseModel):
    date: date
    published_count: int
    read_count: int


class DepartmentReadRateItem(BaseModel):
    department_name: str
    total_users: int
    read_count: int
    read_rate: float


class StatisticsDashboardResponse(BaseModel):
    total_announcements: int
    total_readers: int
    avg_read_rate: float
    trend: List[AnnouncementTrendItem]
    department_rates: List[DepartmentReadRateItem]
