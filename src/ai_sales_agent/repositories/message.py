
from uuid import UUID
from typing import Literal

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.db.message import Message
from ai_sales_agent.db.conversation import Conversation


class MessageRepository:

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        conversation_id: UUID,
        role: Literal["user", "assistant"],
        content: str,
    ) -> Message:
        conversation_statement = (
            select(Conversation)
            .where(Conversation.id == conversation_id)
            .with_for_update()
        )

        await self.session.execute(conversation_statement)

        sequence_statement = (
            select(func.coalesce(func.max(Message.sequence_number), 0))
            .where(Message.conversation_id == conversation_id)
        )

        result = await self.session.execute(sequence_statement)
        next_sequence = result.scalar_one() + 1

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sequence_number=next_sequence,
        )

        self.session.add(message)
        await self.session.flush()

        return message

    async def get_by_conversation(
        self,
        conversation_id: UUID,
    ) -> list[Message]:

        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.sequence_number.asc())
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())
