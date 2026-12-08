
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.db.product import Product
from ai_sales_agent.shemas.product import ProductFilters


class ProductRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, product_data: dict) -> Product:
        product = Product(**product_data)

        self.session.add(product)

        await self.session.flush()

        return product

    async def get_by_id(self, product_id: UUID) -> Product | None:
        statement = select(Product).where(Product.id == product_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Product | None:
        statement = select(Product).where(
            Product.slug == slug,
            Product.is_active.is_(True),
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def slug_exists(self, slug: str) -> bool:
        statement = select(Product.id).where(
            Product.slug == slug
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none() is not None

    async def get_all(self) -> list[Product]:
        statement = (
            select(Product)
            .where(Product.is_active.is_(True))
            .order_by(Product.created_at.desc())
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())

    async def get_filtered(
            self,
            filters: ProductFilters,
    ) -> tuple[list[Product], int]:

        # 1.Query create
        statement = select(Product).where(
            Product.is_active.is_(True)
        )

        # 2. Search Filter
        if filters.search:
            search_term = f"%{filters.search}%"

            statement = statement.where(
                Product.name.ilike(search_term)
                | Product.brand.ilike(search_term)
                | Product.slug.ilike(search_term)
            )

        # 3. Category Filter
        if filters.category:
            statement = statement.where(
                Product.category == filters.category
            )

        # 4. Minimum Price Filter
        if filters.min_price is not None:
            statement = statement.where(
                Product.price >= filters.min_price
            )

        # 5. Maximum Price Filter
        if filters.max_price is not None:
            statement = statement.where(
                Product.price <= filters.max_price
            )

        # 6. Minimum Stock Filter
        if filters.min_stock is not None:
            statement = statement.where(
                Product.stock >= filters.min_stock
            )

        # 7. Maximum Stock Filter
        if filters.max_stock is not None:
            statement = statement.where(
                Product.stock <= filters.max_stock
            )

        # 8.total number of matching Product
        count_statement = (
            select(func.count())
            .select_from(statement.subquery())
        )

        count_result = await self.session.execute(count_statement)
        total = count_result.scalar_one()

        # 9. Pagination ও Sorting
        offset = (filters.page - 1) * filters.limit

        statement = (
            statement
            .order_by(Product.created_at.desc(), Product.id.asc())
            .offset(offset)
            .limit(filters.limit)
        )

        # 10. Query Execute
        result = await self.session.execute(statement)

        products = list(result.scalars().all())

        return products, total


    async def save(self, product: Product) -> Product:
        await self.session.flush()
        await self.session.refresh(product)
        return product

    async def update(self, product: Product, product_data: dict) -> Product:
        for key, value in product_data.items():
            setattr(product, key, value)

        await self.session.flush()

        return product

    async def delete(self, product: Product) -> None:
        await self.session.delete(product)
        await self.session.flush()
