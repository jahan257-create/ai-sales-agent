
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from ai_sales_agent.main import app
from ai_sales_agent.db.dependencies import get_product_service
from ai_sales_agent.routers.product import router as product_router
from ai_sales_agent.db.dependencies_auth import get_auth_service
from contextlib import asynccontextmanager
from ai_sales_agent.db.dependencies_chat import get_chat_service
from ai_sales_agent.auth.dependencies import get_current_user




def find_admin_dependency():
    """
    Product router-এর Admin role checker খুঁজে বের করে।
    """
    for route in product_router.routes:
        if isinstance(route, APIRoute):
            for dependency in route.dependant.dependencies:
                dependency_call = dependency.call

                if (
                    getattr(dependency_call, "__name__", None)
                    == "role_checker"
                ):
                    return dependency_call

    raise RuntimeError("Product Admin dependency not found")
@pytest.fixture(scope="module")
def fake_product_service():
    """
    আসল ProductService-এর পরিবর্তে mock service দেয়।
    """
    service = Mock()

    service.create_product = AsyncMock()
    service.get_all_products = AsyncMock()
    service.get_product = AsyncMock()
    service.update_product = AsyncMock()
    service.delete_product = AsyncMock()

    return service

@pytest.fixture(scope="module")
def fake_auth_service():
    service = Mock()

    service.register = AsyncMock()
    service.login = AsyncMock()

    return service

@pytest.fixture(scope="module")
def fake_chat_service():
    service = Mock()
    service.reply = AsyncMock()
    return service


@pytest.fixture(autouse=True)
def reset_service_mocks(
    fake_product_service,
    fake_auth_service,
    fake_chat_service,
):
    fake_product_service.reset_mock(
        return_value=True,
        side_effect=True,
    )

    fake_auth_service.reset_mock(
        return_value=True,
        side_effect=True,
    )

    fake_chat_service.reset_mock(
        return_value=True,
        side_effect=True,
    )
@pytest.fixture(scope="module")
def client(fake_product_service, fake_auth_service,
    fake_chat_service):

    original_overrides = app.dependency_overrides.copy()
    original_lifespan = app.router.lifespan_context

    admin_dependency = find_admin_dependency()

    fake_admin = SimpleNamespace(
        id=1,
        role_id=1,
    )

    app.dependency_overrides[get_product_service] = (
        lambda: fake_product_service
    )

    app.dependency_overrides[admin_dependency] = (
        lambda: fake_admin
    )

    app.dependency_overrides[get_auth_service] = (
        lambda: fake_auth_service
    )
    fake_user = SimpleNamespace(
        id=1,
        role_id=2,
    )

    app.dependency_overrides[get_chat_service] = (
        lambda: fake_chat_service
    )

    app.dependency_overrides[get_current_user] = (
        lambda: fake_user
    )

    @asynccontextmanager
    async def test_lifespan(app):
        yield

    # API tests-এর সময় real MCP lifespan চালু হবে না
    app.router.lifespan_context = test_lifespan

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.router.lifespan_context = original_lifespan

        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)


