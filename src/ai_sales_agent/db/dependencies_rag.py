
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.config import get_settings
from ai_sales_agent.db.dependencies import get_db
from ai_sales_agent.integrations.llm.embedding import (
    GeminiEmbeddingProvider,
)
from ai_sales_agent.services.rag import RAGService


async def get_rag_service(
    session: AsyncSession = Depends(get_db),
) -> RAGService:

    settings = get_settings()

    embedding_provider = GeminiEmbeddingProvider(
        api_key=settings.GEMINI_API_KEY.get_secret_value()
    )

    return RAGService(
        session=session,
        embedding_provider=embedding_provider,
    )


RAGServiceDep = Annotated[
    RAGService,
    Depends(get_rag_service),
]
