"""add owner_id to tasks

Revision ID: 3d6f0af679a1
Revises: af92bacc8efc
Create Date: 2026-02-11 20:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "3d6f0af679a1"
down_revision: Union[str, Sequence[str], None] = "af92bacc8efc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("tasks", sa.Column("owner_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_tasks_owner_id_users",
        "tasks",
        "users",
        ["owner_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index("ix_tasks_owner_id_id", "tasks", ["owner_id", "id"], unique=False)

    bind = op.get_bind()
    null_owner_task_count = bind.execute(
        sa.text("SELECT COUNT(*) FROM tasks WHERE owner_id IS NULL")
    ).scalar_one()

    if null_owner_task_count > 0:
        owner_id = bind.execute(sa.text("SELECT id FROM users ORDER BY id LIMIT 1")).scalar_one_or_none()
        if owner_id is None:
            owner_id = bind.execute(
                sa.text(
                    """
                    INSERT INTO users (email, hashed_password, is_active)
                    VALUES (:email, :hashed_password, :is_active)
                    RETURNING id
                    """
                ),
                {
                    "email": "legacy-owner@example.local",
                    "hashed_password": "legacy-password",
                    "is_active": True,
                },
            ).scalar_one()

        bind.execute(
            sa.text("UPDATE tasks SET owner_id = :owner_id WHERE owner_id IS NULL"),
            {"owner_id": owner_id},
        )

    op.alter_column("tasks", "owner_id", nullable=False)


def downgrade() -> None:
    op.drop_index("ix_tasks_owner_id_id", table_name="tasks")
    op.drop_constraint("fk_tasks_owner_id_users", "tasks", type_="foreignkey")
    op.drop_column("tasks", "owner_id")
