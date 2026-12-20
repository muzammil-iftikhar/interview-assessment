"""Add status to Item

Revision ID: c4a9e7b2d6f1
Revises: 8f3c2a1b9d4e
Create Date: 2026-12-20 13:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "c4a9e7b2d6f1"
down_revision = "8f3c2a1b9d4e"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "item",
        sa.Column(
            "status",
            sa.String(),
            nullable=False,
            server_default=sa.text("'pending'"),
        ),
    )


def downgrade():
    op.drop_column("item", "status")
