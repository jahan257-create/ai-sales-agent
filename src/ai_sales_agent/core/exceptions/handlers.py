
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ai_sales_agent.core.exceptions.errors import (
    NotFoundError,
    ConflictError,
)
from ai_sales_agent.core.exceptions.errors import (
    LLMUnavailableError
)

def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(NotFoundError)
    async def not_found_handler(
        request: Request,
        exc: NotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )

    @app.exception_handler(ConflictError)
    async def conflict_handler(
        request: Request,
        exc: ConflictError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )

    @app.exception_handler(LLMUnavailableError)
    async def llm_unavailable(
            _: Request,
            exc: LLMUnavailableError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={
                "detail": "The assistant is unavailable. Try again later."
            },
        )
