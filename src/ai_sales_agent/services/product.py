
from uuid import UUID

from ai_sales_agent.repositories.product import ProductRepository
from ai_sales_agent.shemas.product import ProductCreate, ProductUpdate
from ai_sales_agent.core.exceptions.errors import (
    NotFoundError,
    ConflictError,
)
from ai_sales_agent.shemas.product import ProductFilters

class ProductService:

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def create_product(self, data: ProductCreate):
        # Check whether the slug already exists
        existing = await self.repository.get_by_slug(data.slug)

        if existing:
               raise ConflictError("Product", data.slug)

        # Convert schema data into dictionary
        product_data = data.model_dump()

        # Create product through repository
        product = await self.repository.create(product_data)

        return product

    async def get_product(self, product_id: UUID):
        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise NotFoundError("Product", str(product_id))

        return product

    async def get_all_products(self, filters: ProductFilters):
        products, total = await self.repository.get_filtered(filters)

        return {
            "items": products,
            "total": total,
            "page": filters.page,
            "limit": filters.limit,
            "pages": (total + filters.limit - 1) // filters.limit
        }

    async def update_product(
        self,
        product_id: UUID,
        data: ProductUpdate,
    ):
        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise NotFoundError("Product", str(product_id))

        # Only update fields sent by the client
        update_data = data.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )

        product = await self.repository.update(product, update_data)

        return product

    async def delete_product(self, product_id: UUID):
        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise NotFoundError("Product", str(product_id))

        # Archive product instead of permanent deletion
        product.is_active = False

        await self.repository.save(product)
