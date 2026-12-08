
from typing import Annotated

from fastapi import Depends

from ai_sales_agent.integrations.llm.dependencies import LLMDep
from ai_sales_agent.services.chat import ChatService
from ai_sales_agent.db.dependencies import (
    ProductServiceDep,
    SessionDep,
)
from ai_sales_agent.repositories.conversation import (
    ConversationRepository,
)
from ai_sales_agent.repositories.message import (
    MessageRepository,
)
from ai_sales_agent.db.dependencies_rag import RAGServiceDep


def get_conversation_repository(
    session: SessionDep,
) -> ConversationRepository:
    return ConversationRepository(session)


ConversationRepositoryDep = Annotated[
    ConversationRepository,
    Depends(get_conversation_repository),
]


def get_message_repository(
    session: SessionDep,
) -> MessageRepository:
    return MessageRepository(session)


MessageRepositoryDep = Annotated[
    MessageRepository,
    Depends(get_message_repository),
]


def get_chat_service(
    llm: LLMDep,
    products: ProductServiceDep,
    conversations: ConversationRepositoryDep,
    messages: MessageRepositoryDep,
    rag: RAGServiceDep,
) -> ChatService:

    return ChatService(
        llm=llm,
        products=products,
        conversations=conversations,
        messages=messages,
        rag=rag,
    )


ChatServiceDep = Annotated[
    ChatService,
    Depends(get_chat_service),
]
