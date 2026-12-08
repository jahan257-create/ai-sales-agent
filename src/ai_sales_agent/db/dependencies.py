
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.db.session import AsyncSessionLocal
from typing import Annotated

from fastapi import Depends

from ai_sales_agent.repositories.product import ProductRepository
from ai_sales_agent.services.product import ProductService

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()

        except Exception:
            await session.rollback()
            raise

SessionDep = Annotated[
    AsyncSession,
    Depends(get_db)
]

async def get_product_repository(
    session: SessionDep,
) -> ProductRepository:
    return ProductRepository(session)


ProductRepositoryDep = Annotated[
    ProductRepository,
    Depends(get_product_repository)
]

async def get_product_service(
    repository: ProductRepositoryDep,
) -> ProductService:
    return ProductService(repository)


ProductServiceDep = Annotated[
    ProductService,
    Depends(get_product_service)
]