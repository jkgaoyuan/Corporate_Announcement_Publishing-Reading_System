import pytest
from datetime import datetime, timezone, timedelta
from sqlalchemy import select

from app.models.announcement import Announcement
from app.models.category import Category
from app.models.user import User
from app.jobs.archive import archive_expired_announcements


@pytest.mark.asyncio
async def test_archive_expired_announcements(db, seeded_roles):
    """API-ARC-001: 过期公告被自动归档并关闭评论"""
    # Create a category and user
    category = Category(name="测试分类", code="TEST", status=1)
    db.add(category)
    await db.flush()

    user = User(
        username="archive_test_user",
        password="hashed",
        real_name="测试用户",
        status=1,
    )
    db.add(user)
    await db.flush()

    # Create an expired announcement
    expired = Announcement(
        title="过期公告",
        content="已过期",
        category_id=category.id,
        publisher_id=user.id,
        status="PUBLISHED",
        priority="NORMAL",
        scope_type="ALL",
        expiry_date=datetime.now(timezone.utc) - timedelta(days=1),
        is_comment_enabled=True,
    )
    db.add(expired)

    # Create a non-expired announcement
    active = Announcement(
        title="活跃公告",
        content="未过期",
        category_id=category.id,
        publisher_id=user.id,
        status="PUBLISHED",
        priority="NORMAL",
        scope_type="ALL",
        expiry_date=datetime.now(timezone.utc) + timedelta(days=7),
        is_comment_enabled=True,
    )
    db.add(active)
    await db.commit()

    # Run the archive job
    await archive_expired_announcements(db)

    # Refresh from DB
    await db.refresh(expired)
    await db.refresh(active)

    assert expired.status == "ARCHIVED"
    assert expired.is_comment_enabled is False
    assert active.status == "PUBLISHED"
    assert active.is_comment_enabled is True


@pytest.mark.asyncio
async def test_archive_no_expiry_date_unchanged(db, seeded_roles):
    """API-ARC-002: 无 expiry_date 的公告不受影响"""
    category = Category(name="测试分类2", code="TEST2", status=1)
    db.add(category)
    await db.flush()

    user = User(
        username="archive_test_user2",
        password="hashed",
        real_name="测试用户2",
        status=1,
    )
    db.add(user)
    await db.flush()

    no_expiry = Announcement(
        title="无过期日期",
        content="长期有效",
        category_id=category.id,
        publisher_id=user.id,
        status="PUBLISHED",
        priority="NORMAL",
        scope_type="ALL",
        expiry_date=None,
        is_comment_enabled=True,
    )
    db.add(no_expiry)
    await db.commit()

    await archive_expired_announcements(db)

    await db.refresh(no_expiry)
    assert no_expiry.status == "PUBLISHED"
    assert no_expiry.is_comment_enabled is True
