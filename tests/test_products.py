
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import HTTPException
from starlette import status
from ai_sales_agent.shemas.product import Category
from ai_sales_agent.core.exceptions.errors import ConflictError
from ai_sales_agent.core.exceptions.errors import NotFoundError



def test_admin_can_create_product(client, fake_product_service):
    product_id = uuid4()
    now = datetime.now(timezone.utc)

    fake_product = {
        "id": product_id,
        "name": "Dell Inspiron 15",
        "slug": "dell-inspiron-15",
        "brand": "Dell",
        "category": Category.LAPTOP,
        "price": "75000.00",
        "stock": 10,
        "warranty_months": 12,
        "specs": {"processor": "Intel Core i5"},
        "is_active": True,
        "in_stock": True,
        "created_at": now,
        "updated_at": now,
    }

    fake_product_service.create_product.return_value = fake_product

    response = client.post(
        "/api/v1/products",
        json={
            "name": "Dell Inspiron 15",
            "slug": "dell-inspiron-15",
            "brand": "Dell",
            "category": "laptop",
            "price": "75000.00",
            "stock": 10,
            "warranty_months": 12,
            "specs": {"processor": "Intel Core i5"},
            "is_active": True,
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Dell Inspiron 15"
    assert response.json()["slug"] == "dell-inspiron-15"

    fake_product_service.create_product.assert_awaited_once()

def test_create_product_with_invalid_data(client, fake_product_service):
    response = client.post(
        "/api/v1/products",
        json={
            "name": "D",  # Minimum 2 characters required
            "slug": "Invalid Slug",  # Invalid slug format
            "brand": "Dell",
            "category": "laptop",
            "price": "-100",
            "stock": -5,
        },
    )

    assert response.status_code == 422

    # Invalid input à¦¹à¦²à§‡ service call à¦¹à¦“à§Ÿà¦¾à¦° à¦•à¦¥à¦¾ à¦¨à§Ÿ
    fake_product_service.create_product.assert_not_awaited()


def test_create_product_with_duplicate_slug(client, fake_product_service):


    fake_product_service.create_product.side_effect = ConflictError(
        "Product",
        "dell-inspiron-15",
    )

    response = client.post(
        "/api/v1/products",
        json={
            "name": "Dell Inspiron 15",
            "slug": "dell-inspiron-15",
            "brand": "Dell",
            "category": "laptop",
            "price": "75000.00",
            "stock": 10,
            "warranty_months": 12,
        },
    )

    assert response.status_code == 409


def test_admin_can_get_product_list(client, fake_product_service):
    from datetime import datetime, timezone
    from uuid import uuid4

    from ai_sales_agent.db.enums import Category

    now = datetime.now(timezone.utc)

    fake_product = {
        "id": uuid4(),
        "name": "Dell Inspiron 15",
        "slug": "dell-inspiron-15",
        "brand": "Dell",
        "category": Category.LAPTOP,
        "price": "75000.00",
        "stock": 10,
        "warranty_months": 12,
        "specs": {"processor": "Intel Core i5"},
        "is_active": True,
        "in_stock": True,
        "created_at": now,
        "updated_at": now,
    }

    fake_product_service.get_all_products.return_value = {
        "items": [fake_product],
        "total": 1,
        "page": 1,
        "limit": 10,
        "pages": 1,
    }

    response = client.get("/api/v1/products?page=1&limit=10")

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Dell Inspiron 15"
    assert data["total"] == 1
    assert data["page"] == 1
    assert data["limit"] == 10
    assert data["pages"] == 1

    fake_product_service.get_all_products.assert_awaited_once()


def test_admin_can_get_product_details(client, fake_product_service):
    from datetime import datetime, timezone
    from uuid import uuid4

    from ai_sales_agent.db.enums import Category

    product_id = uuid4()
    now = datetime.now(timezone.utc)

    fake_product = {
        "id": product_id,
        "name": "Dell Inspiron 15",
        "slug": "dell-inspiron-15",
        "brand": "Dell",
        "category": Category.LAPTOP,
        "price": "75000.00",
        "stock": 10,
        "warranty_months": 12,
        "specs": {"processor": "Intel Core i5"},
        "is_active": True,
        "in_stock": True,
        "created_at": now,
        "updated_at": now,
    }

    fake_product_service.get_product.return_value = fake_product

    response = client.get(f"/api/v1/products/{product_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(product_id)
    assert data["name"] == "Dell Inspiron 15"
    assert data["brand"] == "Dell"
    assert data["price"] == "75000.00"

    fake_product_service.get_product.assert_awaited_once_with(product_id)
def test_get_product_not_found(client, fake_product_service):
    product_id = uuid4()

    fake_product_service.get_product.side_effect = NotFoundError(
        "Product", str(product_id)
    )

    response = client.get(f"/api/v1/products/{product_id}")

    assert response.status_code == 404

    fake_product_service.get_product.assert_awaited_once_with(product_id)


def test_admin_can_update_product(client, fake_product_service):
    from datetime import datetime, timezone

    from ai_sales_agent.db.enums import Category

    product_id = uuid4()
    now = datetime.now(timezone.utc)

    updated_product = {
        "id": product_id,
        "name": "Dell Inspiron 16",
        "slug": "dell-inspiron-15",
        "brand": "Dell",
        "category": Category.LAPTOP,
        "price": "80000.00",
        "stock": 8,
        "warranty_months": 12,
        "specs": {"processor": "Intel Core i7"},
        "is_active": True,
        "in_stock": True,
        "created_at": now,
        "updated_at": now,
    }

    fake_product_service.update_product.return_value = updated_product

    response = client.patch(
        f"/api/v1/products/{product_id}",
        json={
            "name": "Dell Inspiron 16",
            "price": "80000.00",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Dell Inspiron 16"
    assert data["price"] == "80000.00"

    fake_product_service.update_product.assert_awaited_once()


def test_update_product_not_found(client, fake_product_service):
    product_id = uuid4()

    fake_product_service.update_product.side_effect = NotFoundError(
        "Product", str(product_id)
    )

    response = client.patch(
        f"/api/v1/products/{product_id}",
        json={"name": "Updated Product"},
    )

    assert response.status_code == 404


def test_admin_can_delete_product(client, fake_product_service):
    product_id = uuid4()

    response = client.delete(f"/api/v1/products/{product_id}")

    assert response.status_code == 204
    assert response.content == b""

    fake_product_service.delete_product.assert_awaited_once_with(product_id)


def test_delete_product_not_found(client, fake_product_service):
    product_id = uuid4()

    fake_product_service.delete_product.side_effect = NotFoundError(
        "Product", str(product_id)
    )

    response = client.delete(f"/api/v1/products/{product_id}")

    assert response.status_code == 404


def test_get_product_with_invalid_uuid(client, fake_product_service):
    response = client.get("/api/v1/products/invalid-uuid")

    assert response.status_code == 422

    fake_product_service.get_product.assert_not_awaited()

