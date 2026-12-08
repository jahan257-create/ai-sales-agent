from typing import Literal, Protocol,Awaitable, Callable

from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str

ToolHandler = Callable[..., Awaitable[dict]]

class LLMProvider(Protocol):

    async def chat(
        self,
        system: str,
        messages: list[ChatMessage]
    ) -> str:
        ...

    async def chat_with_tools(
            self,
            system: str,
            messages: list[ChatMessage],
            tool_handlers: dict[str, ToolHandler],
    ) -> str:
        ...
