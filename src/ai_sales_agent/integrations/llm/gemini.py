
import logging

from google import genai
from google.genai import errors, types

from ai_sales_agent.core.exceptions.errors import LLMUnavailableError
from ai_sales_agent.integrations.llm.base import ChatMessage, ToolHandler

logger = logging.getLogger(__name__)

ROLES = {
    "user": "user",
    "assistant": "model",
}


class GeminiProvider:

    def __init__(self, api_key: str, model: str) -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model

    async def chat(
        self,
        system: str,
        messages: list[ChatMessage],
    ) -> str:

        contents = [
            types.Content(
                role=ROLES[message.role],
                parts=[types.Part.from_text(text=message.content)],
            )
            for message in messages
        ]

        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                ),
            )
        except errors.APIError as exc:
            logger.exception("Gemini API request failed")
            raise LLMUnavailableError(str(exc)) from exc

        return self._get_text(response)

    async def chat_with_tools(
        self,
        system: str,
        messages: list[ChatMessage],
        tool_handlers: dict[str, ToolHandler],
    ) -> str:

        function_declarations = [
            types.FunctionDeclaration(
                name="search_products",
                description=(
                    "Search active products by name, brand, "
                    "or price range. Use this when the customer "
                    "asks for product recommendations or options."
                ),
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Product name or brand to search",
                        },
                        "min_price": {
                            "type": "number",
                            "description": "Minimum product price",
                        },
                        "max_price": {
                            "type": "number",
                            "description": "Maximum product price",
                        },
                        "in_stock_only": {
                            "type": "boolean",
                            "description": "Return only products in stock",
                        },
                    },
                },
            ),
            types.FunctionDeclaration(
                name="check_product_availability",
                description=(
                    "Check the current stock quantity of a specific "
                    "product. Use this when the customer asks whether "
                    "a product is available."
                ),
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "product_name": {
                            "type": "string",
                            "description": "Name of the product",
                        },
                    },
                    "required": ["product_name"],
                },
            ),
        ]

        tool = types.Tool(
            function_declarations=function_declarations,
        )

        contents = [
            types.Content(
                role=ROLES[message.role],
                parts=[types.Part.from_text(text=message.content)],
            )
            for message in messages
        ]

        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    tools=[tool],
                ),
            )

            # Maximum 5 function-calling rounds
            for _ in range(5):

                function_calls = response.function_calls or []

                # No tool call: return final answer
                if not function_calls:
                    return self._get_text(response)

                if not response.candidates:
                    raise LLMUnavailableError(
                        "Gemini did not return a function call candidate"
                    )

                model_content = response.candidates[0].content

                if model_content is None:
                    raise LLMUnavailableError(
                        "Gemini returned an invalid tool call"
                    )

                contents.append(model_content)

                function_response_parts = []

                for function_call in function_calls:

                    name = function_call.name
                    arguments = dict(function_call.args or {})

                    handler = tool_handlers.get(name)

                    if handler is None:
                        result = {"error": "Unknown tool"}
                    else:
                        try:
                            result = await handler(**arguments)
                        except Exception:
                            logger.exception(
                                "Tool execution failed: %s",
                                name,
                            )
                            result = {
                                "error": "Tool execution failed"
                            }

                    function_response_parts.append(
                        types.Part.from_function_response(
                            name=name,
                            response=result,
                        )
                    )

                contents.append(
                    types.Content(
                        role="user",
                        parts=function_response_parts,
                    )
                )

                response = await self.client.aio.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system,
                        tools=[tool],
                    ),
                )

            raise LLMUnavailableError(
                "Maximum tool-calling rounds exceeded"
            )

        except errors.APIError as exc:
            logger.exception("Gemini tool-calling request failed")
            raise LLMUnavailableError(str(exc)) from exc

    @staticmethod
    def _get_text(response) -> str:
        reply = response.text

        if not reply or not reply.strip():
            logger.warning("Gemini returned an empty response")
            raise LLMUnavailableError(
                "Gemini returned an empty response"
            )

        return reply
