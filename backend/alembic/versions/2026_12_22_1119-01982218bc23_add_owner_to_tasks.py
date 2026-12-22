"""add owner to tasks

Revision ID: 01982218bc23
Revises: 18a8acd6ede2
Create Date: 2026-12-22 11:19:23.525852+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# Revision identifiers, used by Alembic. Do not change them.
revision: str = "01982218bc23"
down_revision: str | Sequence[str] | None = "18a8acd6ede2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("tasks", sa.Column("owner_id", sa.Uuid(), nullable=False))
    op.create_index(op.f("ix_tasks_owner_id"), "tasks", ["owner_id"], unique=False)
    op.create_foreign_key(
        op.f("fk_tasks_owner_id_users"), "tasks", "users", ["owner_id"], ["id"], ondelete="CASCADE"
    )


def downgrade() -> None:
    op.drop_constraint(op.f("fk_tasks_owner_id_users"), "tasks", type_="foreignkey")
    op.drop_index(op.f("ix_tasks_owner_id"), table_name="tasks")
    op.drop_column("tasks", "owner_id")
