
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import AsyncMock

import pytest

from ai_sales_agent.services.chat import ChatService
from ai_sales_agent.shemas.chat import ChatRequest
from ai_sales_agent.integrations.llm.base import ChatMessage
from ai_sales_agent.core.exceptions.errors import LLMUnavailableError


@pytest.fixture
def chat_dependencies():
    llm = SimpleNamespace(
        chat_with_tools=AsyncMock(return_value="The product is available.")
    )

    products = SimpleNamespace(
        get_all_products=AsyncMock(
            return_value={"items": [], "total": 0}
        )
    )

    conversations = SimpleNamespace(
        create=AsyncMock(),
        get_by_id_for_user=AsyncMock(),
    )

    messages = SimpleNamespace(
        get_by_conversation=AsyncMock(return_value=[]),
        create=AsyncMock(),
    )

    rag = SimpleNamespace(
        retrieve_context=AsyncMock(return_value="")
    )

    service = ChatService(
        llm=llm,
        products=products,
        conversations=conversations,
        messages=messages,
        rag=rag,
    )

    return {
        "service": service,
        "llm": llm,
        "products": products,
        "conversations": conversations,
        "messages": messages,
        "rag": rag,
    }


@pytest.mark.asyncio
async def test_chat_creates_new_conversation(chat_dependencies):
    deps = chat_dependencies

    conversation_id = uuid4()

    deps["conversations"].create.return_value = SimpleNamespace(
        id=conversation_id
    )

    user = SimpleNamespace(id=1)
    data = ChatRequest(message="Is iPhone available?")

    result = await deps["service"].reply(data=data, user=user)

    assert result.conversation_id == conversation_id
    assert result.reply == "The product is available."

    deps["conversations"].create.assert_awaited_once_with(
        user_id=user.id,
        title=data.message[:255],
    )

    assert deps["messages"].create.await_count == 2
    deps["llm"].chat_with_tools.assert_awaited_once()


@pytest.mark.asyncio
async def test_chat_uses_existing_conversation_history(chat_dependencies):
    deps = chat_dependencies

    conversation_id = uuid4()

    conversation = SimpleNamespace(id=conversation_id)

    deps["conversations"].get_by_id_for_user.return_value = conversation

    previous_message = SimpleNamespace(
        role="assistant",
        content="Hello! How can I help?",
    )

    deps["messages"].get_by_conversation.return_value = [
        previous_message
    ]

    user = SimpleNamespace(id=1)

    data = ChatRequest(
        message="Show me available phones",
        conversation_id=conversation_id,
    )

    result = await deps["service"].reply(data=data, user=user)

    assert result.conversation_id == conversation_id

    deps["conversations"].get_by_id_for_user.assert_awaited_once_with(
        conversation_id=conversation_id,
        user_id=user.id,
    )

    call_kwargs = deps["llm"].chat_with_tools.await_args.kwargs
    llm_messages = call_kwargs["messages"]

    assert len(llm_messages) == 2
    assert llm_messages[0].content == "Hello! How can I help?"
    assert llm_messages[1].content == "Show me available phones"


@pytest.mark.asyncio
async def test_chat_raises_error_for_missing_conversation(chat_dependencies):
    deps = chat_dependencies

    deps["conversations"].get_by_id_for_user.return_value = None

    user = SimpleNamespace(id=1)

    data = ChatRequest(
        message="Hello",
        conversation_id=uuid4(),
    )

    with pytest.raises(ValueError, match="Conversation not found"):
        await deps["service"].reply(data=data, user=user)

    deps["messages"].create.assert_not_awaited()
    deps["llm"].chat_with_tools.assert_not_awaited()


@pytest.mark.asyncio
async def test_chat_raises_error_when_llm_returns_empty_response(
    chat_dependencies,
):
    deps = chat_dependencies

    conversation_id = uuid4()

    deps["conversations"].create.return_value = SimpleNamespace(
        id=conversation_id
    )

    deps["llm"].chat_with_tools.return_value = ""

    user = SimpleNamespace(id=1)
    data = ChatRequest(message="Hello")

    with pytest.raises(LLMUnavailableError):
        await deps["service"].reply(data=data, user=user)

    # User message is saved, but empty assistant response is not saved.
    assert deps["messages"].create.await_count == 1
