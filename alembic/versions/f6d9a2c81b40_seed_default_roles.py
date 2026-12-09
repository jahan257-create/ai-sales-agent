"""seed default admin and customer roles"""

from typing import Sequence, Union

from alembic import op

revision: str = "f6d9a2c81b40"
down_revision: Union[str, Sequence[str], None] = "3a5431344a73"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "INSERT INTO roles (name) VALUES ('admin') "
        "ON CONFLICT (name) DO NOTHING"
    )
    op.execute(
        "INSERT INTO roles (name) VALUES ('customer') "
        "ON CONFLICT (name) DO NOTHING"
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM roles "
        "WHERE name IN ('admin', 'customer') "
        "AND id NOT IN (SELECT role_id FROM users)"
    )
