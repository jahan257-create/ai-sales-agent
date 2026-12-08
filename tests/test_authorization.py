
import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from ai_sales_agent.auth.dependencies import require_role
from ai_sales_agent.repositories.role import RoleRepository


def test_admin_role_is_authorized(monkeypatch):
    fake_admin = SimpleNamespace(
        id=1,
        email="admin@example.com",
        role_id=1,
    )

    async def fake_get_by_id(self, role_id):
        assert role_id == 1
        return SimpleNamespace(id=1, name="admin")

    monkeypatch.setattr(
        RoleRepository,
        "get_by_id",
        fake_get_by_id,
    )

    admin_checker = require_role("admin")

    result = asyncio.run(
        admin_checker(user=fake_admin, session=None)
    )

    assert result == fake_admin


def test_customer_cannot_access_admin_route(monkeypatch):
    fake_customer = SimpleNamespace(
        id=2,
        email="customer@example.com",
        role_id=2,
    )

    async def fake_get_by_id(self, role_id):
        assert role_id == 2
        return SimpleNamespace(id=2, name="customer")

    monkeypatch.setattr(
        RoleRepository,
        "get_by_id",
        fake_get_by_id,
    )

    admin_checker = require_role("admin")

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(
            admin_checker(user=fake_customer, session=None)
        )

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "You do not have permission"


def test_customer_role_is_authorized(monkeypatch):
    fake_customer = SimpleNamespace(
        id=2,
        email="customer@example.com",
        role_id=2,
    )

    async def fake_get_by_id(self, role_id):
        assert role_id == 2
        return SimpleNamespace(id=2, name="customer")

    monkeypatch.setattr(
        RoleRepository,
        "get_by_id",
        fake_get_by_id,
    )

    customer_checker = require_role("customer")

    result = asyncio.run(
        customer_checker(user=fake_customer, session=None)
    )

    assert result == fake_customer


def test_user_with_missing_role_is_rejected(monkeypatch):
    fake_user = SimpleNamespace(
        id=3,
        email="unknown@example.com",
        role_id=99,
    )

    async def fake_get_by_id(self, role_id):
        return None

    monkeypatch.setattr(
        RoleRepository,
        "get_by_id",
        fake_get_by_id,
    )

    admin_checker = require_role("admin")

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(
            admin_checker(user=fake_user, session=None)
        )

    assert exc_info.value.status_code == 403
