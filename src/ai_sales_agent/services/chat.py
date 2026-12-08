
from decimal import Decimal

from ai_sales_agent.core.exceptions.errors import LLMUnavailableError
from ai_sales_agent.integrations.llm.base import (
    ChatMessage,
    LLMProvider,
)
from ai_sales_agent.shemas.product import ProductFilters
from ai_sales_agent.shemas.chat import (
    ChatRequest,
    ChatResponse,
)
from ai_sales_agent.services.product import ProductService
from ai_sales_agent.prompts import build_system_prompt
from ai_sales_agent.repositories.conversation import ConversationRepository
from ai_sales_agent.repositories.message import MessageRepository
from ai_sales_agent.db.user import User
from ai_sales_agent.services.rag import RAGService



class ChatService:

    def __init__(
        self,
        llm: LLMProvider,
        products: ProductService,
        conversations: ConversationRepository,
        messages: MessageRepository,
        rag: RAGService,
    ) -> None:
        self.llm = llm
        self.products = products
        self.conversations = conversations
        self.messages = messages
        self.rag = rag

    async def search_products(
        self,
        query: str = "",
        min_price: float | None = None,
        max_price: float | None = None,
        in_stock_only: bool = False,
    ) -> dict:

        filters = ProductFilters(
            search=query or None,
            min_price=(
                Decimal(str(min_price))
                if min_price is not None else None
            ),
            max_price=(
                Decimal(str(max_price))
                if max_price is not None else None
            ),
            min_stock=1 if in_stock_only else None,
            limit=10,
        )

        catalog = await self.products.get_all_products(filters)

        return {
            "total": catalog["total"],
            "items": [
                {
                    "id": str(product.id),
                    "name": product.name,
                    "brand": product.brand,
                    "category": product.category.value,
                    "price": str(product.price),
                    "stock": product.stock,
                    "in_stock": product.stock > 0,
                }
                for product in catalog["items"]
            ],
        }

    async def check_product_availability(
        self,
        product_name: str,
    ) -> dict:

        catalog = await self.products.get_all_products(
            ProductFilters(
                search=product_name,
                limit=10,
            )
        )

        products = catalog["items"]

        if not products:
            return {
                "found": False,
                "message": "Product not found",
            }

        exact_matches = [
            product
            for product in products
            if product.name.casefold() == product_name.casefold()
        ]

        matches = exact_matches if exact_matches else products

        return {
            "found": True,
            "ambiguous": len(matches) > 1,
            "products": [
                {
                    "name": product.name,
                    "brand": product.brand,
                    "stock": product.stock,
                    "in_stock": product.stock > 0,
                    "price": str(product.price),
                }
                for product in matches
            ],
        }

    async def reply(
        self,
        data: ChatRequest,
        user: User,
    ) -> ChatResponse:

        # 1. Find or create conversation
        if data.conversation_id is None:
            conversation = await self.conversations.create(
                user_id=user.id,
                title=data.message[:255],
            )
        else:
            conversation = (
                await self.conversations.get_by_id_for_user(
                    conversation_id=data.conversation_id,
                    user_id=user.id,
                )
            )

            if conversation is None:
                raise ValueError("Conversation not found")

        # 2. Load previous messages
        previous_messages = (
            await self.messages.get_by_conversation(conversation.id)
        )

        history = [
            ChatMessage(
                role=message.role,
                content=message.content,
            )
            for message in previous_messages
        ]

        # 3. Save user message
        await self.messages.create(
            conversation_id=conversation.id,
            role="user",
            content=data.message,
        )
        system = build_system_prompt([])

        rag_context = await self.rag.retrieve_context(
            data.message
        )

        system += f"""

        RETRIEVED PRODUCT INFORMATION:

        {rag_context if rag_context else "No relevant product information found."}

        Use retrieved information when answering questions
        about product specifications, warranty and features.

        Never invent product specifications or warranty details.
        If relevant information is unavailable, say so.
        """


        system += """

        You are an AI sales assistant.

        You have access to two database tools:

        1. search_products:
           Use it when customers ask for products,
           recommendations, brands, or price ranges.

        2. check_product_availability:
           Use it when customers ask about stock
           or availability of a specific product.

        Always use database tool results for current product
        prices and stock information.

        Never invent product names, prices, or stock quantities.
        If a tool returns no matching products, tell the customer.
        If multiple products match, clarify which product they mean.
        """

        # 5. Prepare messages
        llm_messages = [
            *history,
            ChatMessage(
                role="user",
                content=data.message,
            ),
        ]

        # 6. Register database-backed tools
        tool_handlers = {
            "search_products": self.search_products,
            "check_product_availability": (
                self.check_product_availability
            ),
        }

        # 7. Ask Gemini with function calling
        reply = await self.llm.chat_with_tools(
            system=system,
            messages=llm_messages,
            tool_handlers=tool_handlers,
        )

        if not reply or not reply.strip():
            raise LLMUnavailableError(
                "LLM returned an empty response"
            )

        # 8. Save assistant response
        await self.messages.create(
            conversation_id=conversation.id,
            role="assistant",
            content=reply,
        )

        # 9. Return response
        return ChatResponse(
            conversation_id=conversation.id,
            reply=reply,
        )
