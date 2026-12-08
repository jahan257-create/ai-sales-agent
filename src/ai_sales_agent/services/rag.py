
import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.db.product import Product
from ai_sales_agent.integrations.llm.embedding import (
    GeminiEmbeddingProvider,
)


class RAGService:

    def __init__(
        self,
        session: AsyncSession,
        embedding_provider: GeminiEmbeddingProvider,
    ) -> None:
        self.session = session
        self.embedding_provider = embedding_provider

    @staticmethod
    def product_to_text(product: Product) -> str:
        return f"""
        Product Name: {product.name}
        Brand: {product.brand}
        Category: {product.category.value}
        Price: {product.price} BDT
        Stock: {product.stock}
        Warranty: {product.warranty_months} months
        Specifications: {
            json.dumps(
                product.specs or {},
                ensure_ascii=False,
                sort_keys=True,
            )
        }
        """

    async def ingest_products(self) -> int:

        result = await self.session.execute(
            select(Product).where(Product.is_active.is_(True))
        )

        products = result.scalars().all()
        count = 0

        for start in range(0, len(products), 50):
            batch = products[start:start + 50]

            documents = [
                self.product_to_text(product)
                for product in batch
            ]

            embeddings = await self.embedding_provider.embed_many(
                documents,
                task_type="RETRIEVAL_DOCUMENT",
            )

            for product, embedding in zip(batch, embeddings):
                product.embedding = embedding
                count += 1

            await self.session.flush()

        return count

    async def search(
        self,
        query: str,
        limit: int = 5,
    ) -> list[dict]:

        query_embedding = await self.embedding_provider.embed(
            query,
            task_type="RETRIEVAL_QUERY",
        )

        distance = Product.embedding.cosine_distance(
            query_embedding
        ).label("distance")

        statement = (
            select(Product, distance)
            .where(
                Product.is_active.is_(True),
                Product.embedding.is_not(None),
            )
            .order_by(distance)
            .limit(limit)
        )

        result = await self.session.execute(statement)

        matches = []

        for product, score in result.all():
            matches.append(
                {
                    "name": product.name,
                    "brand": product.brand,
                    "category": product.category.value,
                    "price": str(product.price),
                    "warranty_months": product.warranty_months,
                    "specs": product.specs,
                    "similarity": round(1 - score, 4),
                }
            )

        return matches

    async def retrieve_context(self, query: str) -> str:

        matches = await self.search(query, limit=5)

        if not matches:
            return ""

        return "\n\n".join(
            [
                f"""
                Product: {item['name']}
                Brand: {item['brand']}
                Category: {item['category']}
                Price: {item['price']} BDT
                Warranty: {item['warranty_months']} months
                Specifications: {
                    json.dumps(
                        item['specs'],
                        ensure_ascii=False,
                    )
                }
                """
                for item in matches
            ]
        )
