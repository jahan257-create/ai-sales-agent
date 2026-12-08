
from uuid import UUID
from typing import Literal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.db.message import Message


class MessageRepository:

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        conversation_id: UUID,
        role: Literal["user", "assistant"],
        content: str,
    ) -> Message:

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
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
            .order_by(Message.created_at.asc(), Message.id.asc())
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())
