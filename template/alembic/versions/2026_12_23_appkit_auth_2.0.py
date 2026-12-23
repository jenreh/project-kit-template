"""Bring the appkit-user tables up to the appkit-auth 2.0 schema.

Sessions of appkit-user 1.x are not valid afterwards in all cases; users sign in again.

Revision ID: appkit_auth_2_0
Revises: appkit_user_1_18
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "appkit_auth_2_0"
down_revision: str | None = "appkit_user_1_18"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column("auth_users", "avatar_url", type_=sa.String(1500))
    op.execute("UPDATE auth_users SET last_login = now() WHERE last_login IS NULL")
    op.alter_column("auth_users", "last_login", nullable=False)
    op.create_index(
        "idx_password_reset_requests_created",
        "auth_password_reset_requests",
        ["created"],
    )
    op.create_index(
        "idx_password_reset_requests_email_created",
        "auth_password_reset_requests",
        ["email", "created"],
    )


def downgrade() -> None:
    op.drop_index(
        "idx_password_reset_requests_email_created", "auth_password_reset_requests"
    )
    op.drop_index("idx_password_reset_requests_created", "auth_password_reset_requests")
    op.alter_column("auth_users", "last_login", nullable=True)
    # avatar_url stays wide: narrowing it could cut stored URLs off.
