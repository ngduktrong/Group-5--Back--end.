"""feedbacks: add original_topic

Revision ID: 20261228_0001
Revises: 27f463189b6d
Create Date: 2026-12-28
"""

from alembic import op
import sqlalchemy as sa


revision = "20261228_0001"
down_revision = "27f463189b6d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("feedbacks") as batch_op:
        batch_op.add_column(sa.Column("original_topic", sa.String(length=255), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("feedbacks") as batch_op:
        batch_op.drop_column("original_topic")
