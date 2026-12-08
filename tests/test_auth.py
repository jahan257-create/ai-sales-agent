
from types import SimpleNamespace



def test_user_can_register(client, fake_auth_service):
    fake_user = SimpleNamespace(
        id=10,
        email="customer@example.com",
        full_name="Test Customer",
        role_id=2,
    )

    fake_auth_service.register.return_value = fake_user

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "customer@example.com",
            "full_name": "Test Customer",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 10
    assert data["email"] == "customer@example.com"
    assert data["full_name"] == "Test Customer"
    assert data["role_id"] == 2

    fake_auth_service.register.assert_awaited_once_with(
        email="customer@example.com",
        full_name="Test Customer",
        password="StrongPass123",
    )


def test_register_with_duplicate_email(client, fake_auth_service):
    fake_auth_service.register.side_effect = ValueError(
        "Email already registered"
    )

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "customer@example.com",
            "full_name": "Test Customer",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 400

    assert response.json()["detail"] == "Email already registered"

    fake_auth_service.register.assert_awaited_once()


def test_register_with_invalid_data(client, fake_auth_service):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "invalid-email",
            "full_name": "A",
            "password": "123",
        },
    )

    assert response.status_code == 422

    fake_auth_service.register.assert_not_awaited()


def test_user_can_login(client, fake_auth_service):
    fake_auth_service.login.return_value = "fake-jwt-token"

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "customer@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"] == "fake-jwt-token"
    assert data["token_type"] == "bearer"

    fake_auth_service.login.assert_awaited_once_with(
        email="customer@example.com",
        password="StrongPass123",
    )


def test_login_with_wrong_password(client, fake_auth_service):
    fake_auth_service.login.side_effect = ValueError(
        "Invalid email or password"
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "customer@example.com",
            "password": "WrongPass123",
        },
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Invalid email or password"

    fake_auth_service.login.assert_awaited_once()


def test_login_with_invalid_data(client, fake_auth_service):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "not-an-email",
            "password": "123",
        },
    )

    assert response.status_code == 422

    fake_auth_service.login.assert_not_awaited()
