"""feedbacks: add priority column with check constraint and index

Revision ID: 20261228_0002
Revises: 20261228_0001
Create Date: 2026-12-28
"""

from alembic import op
import sqlalchemy as sa


revision = "20261228_0002"
down_revision = "20261228_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("feedbacks") as batch_op:
        batch_op.add_column(
            sa.Column(
                "priority",
                sa.String(length=16),
                nullable=False,
                server_default="medium",
            )
        )
        batch_op.create_check_constraint(
            "ck_feedbacks_priority",
            "priority IN ('high', 'medium', 'low')",
        )
        batch_op.create_index("ix_feedbacks_priority", ["priority"])


def downgrade() -> None:
    with op.batch_alter_table("feedbacks") as batch_op:
        batch_op.drop_index("ix_feedbacks_priority")
        batch_op.drop_constraint("ck_feedbacks_priority", type_="check")
        batch_op.drop_column("priority")
