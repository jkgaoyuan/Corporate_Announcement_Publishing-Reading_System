from datetime import date

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import AsyncSessionLocal
from app.crud.announcement import announcement_crud

scheduler = AsyncIOScheduler()


async def _do_archive(db: AsyncSession):
    """Perform the actual archive logic."""
    expired = await announcement_crud.find_expired(db, expiry_before=date.today())
    for announcement in expired:
        announcement.status = "ARCHIVED"
        announcement.is_comment_enabled = False
    if expired:
        await db.commit()


async def archive_expired_announcements(db: AsyncSession = None):
    """Archive all published announcements whose expiry_date has passed."""
    if db is not None:
        await _do_archive(db)
    else:
        async with AsyncSessionLocal() as db:
            await _do_archive(db)


def start_archive_job():
    """Register and start the daily archive job."""
    scheduler.add_job(
        archive_expired_announcements,
        trigger=CronTrigger(hour=2, minute=0),
        id="archive_expired_announcements",
        replace_existing=True,
    )
    scheduler.start()


def shutdown_archive_job():
    """Stop the scheduler gracefully."""
    scheduler.shutdown(wait=False)
