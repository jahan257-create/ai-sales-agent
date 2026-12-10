
import json
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from ai_sales_agent.integrations import mcp_server


def make_product(name="iPhone 16"):
    return SimpleNamespace(
        id="123",
        name=name,
        slug="iphone-16",
        brand="Apple",
        category=SimpleNamespace(value="smartphone"),
        price=Decimal("120000.00"),
        stock=10,
        in_stock=True,
        warranty_months=12,
        specs={"storage": "128GB"},
    )


@pytest.fixture
def mock_catalog(monkeypatch):
    session = MagicMock()

    # Mock asynchronous SQLAlchemy query results.
    count_result = MagicMock()
    count_result.scalar_one.return_value = 1

    products_result = MagicMock()
    products_result.scalars.return_value.all.return_value = [
        make_product()
    ]

    session.execute = AsyncMock(
        side_effect=[count_result, products_result]
    )

    session_context = MagicMock()
    session_context.__aenter__ = AsyncMock(return_value=session)
    session_context.__aexit__ = AsyncMock(return_value=None)

    session_factory = MagicMock(return_value=session_context)

    # Keep service mocks for availability and catalog tests.
    service = MagicMock()
    service.get_all_products = AsyncMock(
        return_value={
            "total": 1,
            "items": [make_product()],
        }
    )

    repository_class = MagicMock()
    service_class = MagicMock(return_value=service)

    monkeypatch.setattr(
        mcp_server,
        "AsyncSessionLocal",
        session_factory,
    )

    monkeypatch.setattr(
        mcp_server,
        "ProductRepository",
        repository_class,
    )

    monkeypatch.setattr(
        mcp_server,
        "ProductService",
        service_class,
    )

    return {
        "session": session,
        "service": service,
        "session_factory": session_factory,
        "repository_class": repository_class,
        "service_class": service_class,
    }


def test_serialize_product():
    product = make_product()

    result = mcp_server.serialize_product(product)

    assert result["id"] == "123"
    assert result["name"] == "iPhone 16"
    assert result["brand"] == "Apple"
    assert result["category"] == "smartphone"
    assert result["price"] == "120000.00"
    assert result["stock"] == 10
    assert result["in_stock"] is True
    assert result["specs"] == {"storage": "128GB"}


@pytest.mark.asyncio
async def test_search_products_success(mock_catalog):
    deps = mock_catalog

    result = await mcp_server.search_products(
        query="iPhone",
        in_stock_only=True,
        limit=5,
    )

    assert result["total"] == 1
    assert result["items"][0]["name"] == "iPhone 16"

    # Search executes one count query and one product query.
    assert deps["session"].execute.await_count == 2


@pytest.mark.asyncio
async def test_search_products_invalid_limit():
    result = await mcp_server.search_products(limit=101)

    assert result == {
        "error": "Limit must be between 1 and 100."
    }


@pytest.mark.asyncio
async def test_search_products_invalid_category():
    result = await mcp_server.search_products(
        category="invalid-category"
    )

    assert "error" in result
    assert "Invalid product category" in result["error"]


@pytest.mark.asyncio
async def test_search_products_invalid_price_range():
    result = await mcp_server.search_products(
        min_price=50000,
        max_price=10000,
    )

    assert result == {
        "error": "min_price cannot exceed max_price."
    }


@pytest.mark.asyncio
async def test_check_product_availability_success(mock_catalog):
    deps = mock_catalog

    result = await mcp_server.check_product_availability(
        product_name="iphone 16"
    )

    assert result["found"] is True
    assert result["name"] == "iPhone 16"
    assert result["stock"] == 10
    assert result["in_stock"] is True
    assert result["price"] == "120000.00"


@pytest.mark.asyncio
async def test_check_product_availability_not_found(mock_catalog):
    deps = mock_catalog

    deps["service"].get_all_products.return_value = {
        "total": 0,
        "items": [],
    }

    result = await mcp_server.check_product_availability(
        product_name="Unknown Product"
    )

    assert result["found"] is False
    assert "not found" in result["message"]


@pytest.mark.asyncio
async def test_product_catalog_resource(mock_catalog):
    result = await mcp_server.product_catalog()

    catalog = json.loads(result)

    assert catalog["total"] == 1
    assert len(catalog["products"]) == 1
    assert catalog["products"][0]["name"] == "iPhone 16"


def test_product_recommendation_prompt():
    result = mcp_server.product_recommendation(
        customer_requirement="I need a phone with 128GB storage."
    )

    assert "AI Sales Assistant" in result
    assert "128GB storage" in result
    assert "Never invent product information" in result
    assert "search_products" in result
