"""add sf_id to users

Revision ID: 7889d71b63cb
Revises: 
Create Date: 2026-06-02

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7889d71b63cb"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("sf_id", sa.String(length=100), nullable=True))
    op.create_index(op.f("ix_users_sf_id"), "users", ["sf_id"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_users_sf_id"), table_name="users")
    op.drop_column("users", "sf_id")
