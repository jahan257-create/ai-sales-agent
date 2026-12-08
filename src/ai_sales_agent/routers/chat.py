from fastapi import APIRouter, HTTPException, status

from ai_sales_agent.shemas.chat import (
    ChatRequest,
    ChatResponse,
)
from ai_sales_agent.auth.dependencies import CurrentUserDep

from ai_sales_agent.db.dependencies_chat  import ChatServiceDep


router = APIRouter(
    prefix="/chat",
    tags=["chat"]
)


@router.post(
    "",
    response_model=ChatResponse
)
async def chat(
    data: ChatRequest,
    service: ChatServiceDep,
    current_user: CurrentUserDep,
):
    try:
        return await service.reply(
            data=data,
            user=current_user,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
