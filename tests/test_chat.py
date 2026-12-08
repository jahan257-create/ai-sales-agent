
from uuid import uuid4

from ai_sales_agent.routers.chat import router
from ai_sales_agent.main import app


def test_chat_success(client, fake_chat_service):
    conversation_id = uuid4()

    fake_chat_service.reply.return_value = {
        "conversation_id": conversation_id,
        "reply": "The iPhone 16 is available.",
    }

    response = client.post(
        "/api/v1/chat",
        json={
            "message": "Is iPhone 16 available?"
        },
    )

    assert response.status_code == 200
    assert response.json()["conversation_id"] == str(conversation_id)
    assert response.json()["reply"] == "The iPhone 16 is available."

    fake_chat_service.reply.assert_awaited_once()


def test_chat_with_invalid_data(client):
    response = client.post(
        "/api/v1/chat",
        json={
            "message": ""
        },
    )

    assert response.status_code == 422


def test_chat_with_long_message(client):
    response = client.post(
        "/api/v1/chat",
        json={
            "message": "a" * 2001
        },
    )

    assert response.status_code == 422


def test_chat_conversation_not_found(client, fake_chat_service):
    fake_chat_service.reply.side_effect = ValueError(
        "Conversation not found"
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "message": "Hello",
            "conversation_id": str(uuid4()),
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found"
