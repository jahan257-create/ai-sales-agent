
from uuid import UUID

from ai_sales_agent.db.conversation import Conversation
from ai_sales_agent.db.message import Message
from ai_sales_agent.repositories.conversation import ConversationRepository
from ai_sales_agent.repositories.message import MessageRepository


class ConversationService:

    def __init__(
        self,
        conversations: ConversationRepository,
        messages: MessageRepository,
    ) -> None:
        self.conversations = conversations
        self.messages = messages

    async def get_all(
        self,
        user_id: int,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Conversation]:
        return await self.conversations.get_all_by_user(
            user_id=user_id,
            limit=limit,
            offset=offset,
        )

    async def get_one(
        self,
        conversation_id: UUID,
        user_id: int,
    ) -> Conversation:
        conversation = await self.conversations.get_by_id_for_user(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        if conversation is None:
            raise ValueError("Conversation not found")

        return conversation

    async def get_messages(
        self,
        conversation_id: UUID,
        user_id: int,
    ) -> list[Message]:
        conversation = await self.get_one(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        return await self.messages.get_by_conversation(
            conversation_id=conversation.id,
        )

    async def delete(
        self,
        conversation_id: UUID,
        user_id: int,
    ) -> None:
        conversation = await self.get_one(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        await self.conversations.delete(conversation)
