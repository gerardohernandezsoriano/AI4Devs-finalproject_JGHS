"""Create app_user

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

user_profile = postgresql.ENUM(
    "recent_graduate",
    "job_changer",
    "unemployed",
    "career_changer",
    name="user_profile",
    create_type=False,
)


def upgrade() -> None:
    user_profile.create(op.get_bind())
    op.create_table(
        "app_user",
        sa.Column("user_id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("name", sa.String(100), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("profile", user_profile, nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.PrimaryKeyConstraint("user_id", name=op.f("pk_app_user")),
        sa.UniqueConstraint("email", name=op.f("uq_app_user_email")),
    )


def downgrade() -> None:
    op.drop_table("app_user")
    user_profile.drop(op.get_bind())
