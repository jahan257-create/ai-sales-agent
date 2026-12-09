
from contextlib import asynccontextmanager

from fastapi import FastAPI

from ai_sales_agent.routers.product import router as product_router
from ai_sales_agent.core.exceptions.handlers import (
    register_exception_handlers,
)
from ai_sales_agent.routers.auth import router as auth_router
from ai_sales_agent.routers.chat import router as chat_router
from ai_sales_agent.routers.conversations import (
    router as conversations_router,
)

from ai_sales_agent.integrations.mcp_server import mcp


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="AI Sales Agent API",
    description="API for managing products in the AI Sales Agent",
    version="1.0.0",
    lifespan=lifespan,
)


# Register centralized exception handlers
register_exception_handlers(app)

# Register product routes
app.include_router(product_router, prefix="/api/v1")

app.include_router(
    chat_router,
    prefix="/api/v1",
)

app.include_router(
    auth_router,
    prefix="/api/v1",
)

app.include_router(
    conversations_router,
    prefix="/api/v1",
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to AI Sales Agent API"
    }


# MCP HTTP endpoint
app.mount("/mcp", mcp.streamable_http_app())
