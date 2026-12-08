
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from ai_sales_agent.services.rag import RAGService


@pytest.fixture
def rag_dependencies():
    session = SimpleNamespace(
        execute=AsyncMock(),
        flush=AsyncMock(),
    )

    embedding_provider = SimpleNamespace(
        embed=AsyncMock(return_value=[0.1, 0.2, 0.3]),
        embed_many=AsyncMock(
            return_value=[
                [0.1, 0.2, 0.3],
                [0.4, 0.5, 0.6],
            ]
        ),
    )

    service = RAGService(
        session=session,
        embedding_provider=embedding_provider,
    )

    return {
        "service": service,
        "session": session,
        "embedding": embedding_provider,
    }


def make_product(name="iPhone 16"):
    return SimpleNamespace(
        name=name,
        brand="Apple",
        category=SimpleNamespace(value="smartphone"),
        price=Decimal("120000.00"),
        stock=10,
        warranty_months=12,
        specs={"storage": "128GB"},
        embedding=None,
        is_active=True,
    )


def test_product_to_text():
    product = make_product()

    result = RAGService.product_to_text(product)

    assert "Product Name: iPhone 16" in result
    assert "Brand: Apple" in result
    assert "Category: smartphone" in result
    assert "120000.00 BDT" in result
    assert "128GB" in result


@pytest.mark.asyncio
async def test_ingest_products(rag_dependencies):
    deps = rag_dependencies

    products = [
        make_product("iPhone 16"),
        make_product("Samsung S25"),
    ]

    scalar_result = SimpleNamespace(
        all=lambda: products
    )

    query_result = SimpleNamespace(
        scalars=lambda: scalar_result
    )

    deps["session"].execute.return_value = query_result

    count = await deps["service"].ingest_products()

    assert count == 2

    deps["embedding"].embed_many.assert_awaited_once()

    call_args = deps["embedding"].embed_many.await_args

    assert len(call_args.args[0]) == 2
    assert call_args.kwargs["task_type"] == "RETRIEVAL_DOCUMENT"

    assert products[0].embedding == [0.1, 0.2, 0.3]
    assert products[1].embedding == [0.4, 0.5, 0.6]

    deps["session"].flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_ingest_products_with_no_products(rag_dependencies):
    deps = rag_dependencies

    query_result = SimpleNamespace(
        scalars=lambda: SimpleNamespace(all=lambda: [])
    )

    deps["session"].execute.return_value = query_result

    count = await deps["service"].ingest_products()

    assert count == 0

    deps["embedding"].embed_many.assert_not_awaited()
    deps["session"].flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_search_products(rag_dependencies):
    deps = rag_dependencies

    product = make_product()

    deps["session"].execute.return_value = SimpleNamespace(
        all=lambda: [(product, 0.15)]
    )

    results = await deps["service"].search(
        query="Apple smartphone",
        limit=5,
    )

    assert len(results) == 1
    assert results[0]["name"] == "iPhone 16"
    assert results[0]["brand"] == "Apple"
    assert results[0]["price"] == "120000.00"
    assert results[0]["similarity"] == 0.85

    deps["embedding"].embed.assert_awaited_once_with(
        "Apple smartphone",
        task_type="RETRIEVAL_QUERY",
    )


@pytest.mark.asyncio
async def test_retrieve_context_with_no_matches(rag_dependencies):
    deps = rag_dependencies

    deps["service"].search = AsyncMock(return_value=[])

    context = await deps["service"].retrieve_context(
        "Unknown product"
    )

    assert context == ""

    deps["service"].search.assert_awaited_once_with(
        "Unknown product",
        limit=5,
    )


@pytest.mark.asyncio
async def test_retrieve_context_with_matches(rag_dependencies):
    deps = rag_dependencies

    deps["service"].search = AsyncMock(
        return_value=[
            {
                "name": "iPhone 16",
                "brand": "Apple",
                "category": "smartphone",
                "price": "120000.00",
                "warranty_months": 12,
                "specs": {"storage": "128GB"},
                "similarity": 0.95,
            }
        ]
    )

    context = await deps["service"].retrieve_context(
        "Apple phone"
    )

    assert "iPhone 16" in context
    assert "Apple" in context
    assert "120000.00 BDT" in context
    assert "128GB" in context
