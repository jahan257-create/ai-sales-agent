
import json
from decimal import Decimal
from typing import Any
from sqlalchemy import String, cast, func, or_, select

from ai_sales_agent.db.product import Product
from mcp.server.fastmcp import FastMCP

from ai_sales_agent.db.session import AsyncSessionLocal
from ai_sales_agent.db.enums import Category
from ai_sales_agent.repositories.product import ProductRepository
from ai_sales_agent.services.product import ProductService
from ai_sales_agent.shemas.product import ProductFilters


mcp = FastMCP(
    "AI Sales Agent",
    stateless_http=True,
    json_response=True,
    streamable_http_path="/",
)


def serialize_product(product: Any) -> dict:
    """Convert SQLAlchemy Product into JSON-safe dictionary."""

    return {
        "id": str(product.id),
        "name": product.name,
        "slug": product.slug,
        "brand": product.brand,
        "category": product.category.value,
        "price": str(product.price),
        "stock": product.stock,
        "in_stock": product.in_stock,
        "warranty_months": product.warranty_months,
        "specs": product.specs,
    }



@mcp.tool()
async def search_products(
    query: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    in_stock_only: bool = False,
    limit: int = 10,
) -> dict:
    """
    Search active products by name, brand, slug,
    category, specifications and price range.
    """

    if not 1 <= limit <= 100:
        return {"error": "Limit must be between 1 and 100."}

    # Validate category.
    try:
        selected_category = Category(category) if category else None
    except ValueError:
        return {"error": f"Invalid product category: {category}"}

    # Convert prices safely.
    min_price_value = (
        Decimal(str(min_price)) if min_price is not None else None
    )
    max_price_value = (
        Decimal(str(max_price)) if max_price is not None else None
    )

    if (
        min_price_value is not None
        and min_price_value < 0
    ):
        return {"error": "min_price cannot be negative."}

    if (
        max_price_value is not None
        and max_price_value < 0
    ):
        return {"error": "max_price cannot be negative."}

    if (
        min_price_value is not None
        and max_price_value is not None
        and min_price_value > max_price_value
    ):
        return {"error": "min_price cannot exceed max_price."}

    # Build MCP-specific database filters.
    conditions = [Product.is_active.is_(True)]

    # Search name, brand, slug, category and specifications.
    search_value = query.strip() if query else ""

    if search_value:
        search_term = f"%{search_value}%"

        conditions.append(
            or_(
                Product.name.ilike(search_term),
                Product.brand.ilike(search_term),
                Product.slug.ilike(search_term),
                cast(Product.category, String).ilike(search_term),
                cast(Product.specs, String).ilike(search_term),
            )
        )

    # Apply exact category filter.
    if selected_category is not None:
        conditions.append(
            Product.category == selected_category
        )

    # Apply price filters.
    if min_price_value is not None:
        conditions.append(
            Product.price >= min_price_value
        )

    if max_price_value is not None:
        conditions.append(
            Product.price <= max_price_value
        )

    # Apply stock filter only when requested.
    if in_stock_only:
        conditions.append(Product.stock >= 1)

    async with AsyncSessionLocal() as session:

        # Count matching products.
        count_statement = (
            select(func.count())
            .select_from(Product)
            .where(*conditions)
        )

        count_result = await session.execute(count_statement)
        total = count_result.scalar_one()

        # Retrieve matching products.
        statement = (
            select(Product)
            .where(*conditions)
            .order_by(
                Product.created_at.desc(),
                Product.id.asc(),
            )
            .limit(limit)
        )

        result = await session.execute(statement)
        products = list(result.scalars().all())

        return {
            "total": total,
            "items": [
                serialize_product(product)
                for product in products
            ],
        }

@mcp.tool()
async def check_product_availability(
    product_name: str,
) -> dict:
    """
    Check the stock availability of a product by its exact name.
    """

    filters = ProductFilters(
        search=product_name,
        page=1,
        limit=100,
    )

    async with AsyncSessionLocal() as session:
        repository = ProductRepository(session)
        service = ProductService(repository)

        result = await service.get_all_products(filters)

        product = next(
            (
                item for item in result["items"]
                if item.name.casefold() == product_name.casefold()
            ),
            None,
        )

        if product is None:
            return {
                "found": False,
                "message": "Product not found in the active catalog.",
            }

        return {
            "found": True,
            "name": product.name,
            "stock": product.stock,
            "in_stock": product.in_stock,
            "price": str(product.price),
        }


@mcp.resource("products://catalog")
async def product_catalog() -> str:
    """
    Return all active products from the database catalog.
    """

    filters = ProductFilters(
        page=1,
        limit=100,
    )

    async with AsyncSessionLocal() as session:
        repository = ProductRepository(session)
        service = ProductService(repository)

        result = await service.get_all_products(filters)

        catalog = [
            serialize_product(product)
            for product in result["items"]
        ]

        return json.dumps(
            {
                "total": result["total"],
                "products": catalog,
            },
            ensure_ascii=False,
        )


@mcp.prompt()
def product_recommendation(
    customer_requirement: str,
) -> str:
    """
    Generate a prompt for recommending products from the catalog.
    """

    return f"""
You are an AI Sales Assistant.

Recommend products based on the customer's requirement.

Customer requirement:
{customer_requirement}

Instructions:
- Use the product catalog resource or search_products tool.
- Recommend only products that exist in the database.
- Compare actual prices, specifications and warranty.
- Check stock availability before recommending.
- Never invent product information.
- Explain why each recommended product matches the requirement.
"""

