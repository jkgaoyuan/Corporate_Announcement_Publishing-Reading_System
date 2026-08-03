"""seed test admin user

Revision ID: 5b00f3850f73
Revises: ae0d13aea6b7
Create Date: 2026-08-04 01:17:22.245458

"""
from typing import Sequence, Union

from alembic import op
from passlib.hash import bcrypt
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5b00f3850f73'
down_revision: Union[str, None] = 'ae0d13aea6b7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    hashed_password = bcrypt.hash("admin123")
    op.execute(
        sa.text(
            """
            INSERT INTO "user" (id, username, password, real_name, department_id, status, created_at, updated_at)
            VALUES (1, 'admin', :password, '系统管理员', 1, 1, NOW(), NOW())
            """
        ).bindparams(password=hashed_password)
    )
    op.execute("INSERT INTO user_role (user_id, role_id) VALUES (1, 3)")
    op.execute("SELECT setval('user_id_seq', (SELECT MAX(id) FROM \"user\"))")


def downgrade() -> None:
    op.execute("DELETE FROM user_role WHERE user_id = 1")
    op.execute("DELETE FROM \"user\" WHERE id = 1")
