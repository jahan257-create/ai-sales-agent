
import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from ai_sales_agent.auth.dependencies import get_current_user
from ai_sales_agent.config import get_settings
from ai_sales_agent.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from ai_sales_agent.repositories.user import UserRepository


# 1. Password hash করা হচ্ছে কি না
def test_password_is_hashed():
    password = "StrongPass123"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert len(hashed_password) > 0


# 2. সঠিক password verify হচ্ছে কি না
def test_verify_correct_password():
    password = "StrongPass123"

    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


# 3. ভুল password reject হচ্ছে কি না
def test_verify_wrong_password():
    password = "StrongPass123"

    hashed_password = hash_password(password)

    assert verify_password("WrongPass123", hashed_password) is False


# 4. JWT token তৈরি হচ্ছে কি না
def test_create_access_token():
    token = create_access_token(user_id=10)

    assert isinstance(token, str)
    assert len(token) > 0


# 5. JWT decode করে সঠিক user ID পাওয়া যাচ্ছে কি না
def test_decode_access_token():
    token = create_access_token(user_id=10)

    payload = decode_access_token(token)

    assert payload["sub"] == "10"
    assert "iat" in payload
    assert "exp" in payload


# 6. Invalid JWT reject হচ্ছে কি না
def test_decode_invalid_token():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid.jwt.token")


# 7. Expired JWT reject হচ্ছে কি না
def test_decode_expired_token():
    settings = get_settings()

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "10",
        "iat": now - timedelta(minutes=10),
        "exp": now - timedelta(minutes=5),
    }

    expired_token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM,
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(expired_token)


# 8. Token ছাড়া current user পাওয়া যাবে না
def test_get_current_user_without_token():
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(
            get_current_user(
                credentials=None,
                session=None,
            )
        )

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Authentication required"


# 9. Valid token দিয়ে current user পাওয়া যাচ্ছে কি না
def test_get_current_user_with_valid_token(monkeypatch):
    fake_user = SimpleNamespace(
        id=10,
        email="customer@example.com",
        full_name="Test Customer",
        role_id=2,
    )

    async def fake_get_by_id(self, user_id):
        assert user_id == 10
        return fake_user

    monkeypatch.setattr(
        UserRepository,
        "get_by_id",
        fake_get_by_id,
    )

    token = create_access_token(user_id=10)

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    user = asyncio.run(
        get_current_user(
            credentials=credentials,
            session=None,
        )
    )

    assert user.id == 10
    assert user.email == "customer@example.com"
    assert user.role_id == 2
