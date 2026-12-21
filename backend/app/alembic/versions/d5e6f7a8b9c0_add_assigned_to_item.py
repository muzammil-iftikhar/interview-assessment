"""Add assigned to Item

Revision ID: d5e6f7a8b9c0
Revises: c4a9e7b2d6f1
Create Date: 2026-12-21 09:40:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "d5e6f7a8b9c0"
down_revision = "c4a9e7b2d6f1"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "item",
        sa.Column(
            "assigned",
            sa.String(length=255),
            nullable=False,
            server_default=sa.text("''"),
        ),
    )


def downgrade():
    op.drop_column("item", "assigned")
