
"""add conversations and messages

Revision ID: bdf229296e91
Revises: 692d001a0633
Create Date: 2026-11-27 15:19:18.457504
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "bdf229296e91"
down_revision: Union[str, Sequence[str], None] = "692d001a0633"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
