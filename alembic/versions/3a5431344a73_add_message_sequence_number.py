"""add message sequence number

Revision ID: 3a5431344a73
Revises: 4a9c52901cf9
Create Date: 2026-12-09 12:38:02.238475

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3a5431344a73'
down_revision: Union[str, Sequence[str], None] = '4a9c52901cf9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column(
        "messages",
        sa.Column("sequence_number", sa.Integer(), nullable=True),
    )

    op.execute("""
        WITH numbered AS (
            SELECT
                id,
                ROW_NUMBER() OVER (
                    PARTITION BY conversation_id
                    ORDER BY created_at ASC, id ASC
                ) AS seq
            FROM messages
        )
        UPDATE messages
        SET sequence_number = numbered.seq
        FROM numbered
        WHERE messages.id = numbered.id
    """)

    op.alter_column(
        "messages",
        "sequence_number",
        nullable=False,
    )

    op.create_unique_constraint(
        "uq_message_conversation_sequence",
        "messages",
        ["conversation_id", "sequence_number"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_message_conversation_sequence",
        "messages",
        type_="unique",
    )
    op.drop_column("messages", "sequence_number")
