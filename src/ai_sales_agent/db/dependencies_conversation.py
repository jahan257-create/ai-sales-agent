
from typing import Annotated

from fastapi import Depends

from ai_sales_agent.db.dependencies import SessionDep
from ai_sales_agent.repositories.conversation import ConversationRepository
from ai_sales_agent.repositories.message import MessageRepository
from ai_sales_agent.services.conversation import ConversationService


def get_conversation_service(
    session: SessionDep,
) -> ConversationService:
    return ConversationService(
        conversations=ConversationRepository(session),
        messages=MessageRepository(session),
    )


ConversationServiceDep = Annotated[
    ConversationService,
    Depends(get_conversation_service),
]
