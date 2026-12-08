"""add product embedding

Revision ID: 4a9c52901cf9
Revises: 3c94c8521297
Create Date: 2026-12-06 17:29:18.214901

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector




# revision identifiers, used by Alembic.
revision: str = '4a9c52901cf9'
down_revision: Union[str, Sequence[str], None] = '3c94c8521297'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.add_column(
        "products",
        sa.Column(
            "embedding",
            Vector(768),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column("products", "embedding")





