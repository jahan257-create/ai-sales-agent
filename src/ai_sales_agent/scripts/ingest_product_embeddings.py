
import asyncio

from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from ai_sales_agent.config import get_settings
from ai_sales_agent.integrations.llm.embedding import (
    GeminiEmbeddingProvider,
)
from ai_sales_agent.services.rag import RAGService


async def main():

    settings = get_settings()

    engine = create_async_engine(
        settings.DATABASE_URL,
    )

    SessionLocal = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    provider = GeminiEmbeddingProvider(
        api_key=settings.GEMINI_API_KEY.get_secret_value()
    )

    try:
        async with SessionLocal() as session:

            rag = RAGService(
                session=session,
                embedding_provider=provider,
            )

            count = await rag.ingest_products()

            await session.commit()

            print(
                f"Successfully generated embeddings for {count} products"
            )

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
