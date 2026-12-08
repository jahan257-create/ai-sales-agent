
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response, status

from ai_sales_agent.auth.dependencies import CurrentUserDep
from ai_sales_agent.db.dependencies_conversation import ConversationServiceDep
from ai_sales_agent.shemas.conversation import (
    ConversationRead,
    MessageRead,
)

router = APIRouter(
    prefix="/conversations",
    tags=["conversations"],
)


@router.get(
    "",
    response_model=list[ConversationRead],
)
async def get_conversations(
    current_user: CurrentUserDep,
    service: ConversationServiceDep,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return await service.get_all(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{conversation_id}",
    response_model=ConversationRead,
)
async def get_conversation(
    conversation_id: UUID,
    current_user: CurrentUserDep,
    service: ConversationServiceDep,
):
    try:
        return await service.get_one(
            conversation_id=conversation_id,
            user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageRead],
)
async def get_conversation_messages(
    conversation_id: UUID,
    current_user: CurrentUserDep,
    service: ConversationServiceDep,
):
    try:
        return await service.get_messages(
            conversation_id=conversation_id,
            user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_conversation(
    conversation_id: UUID,
    current_user: CurrentUserDep,
    service: ConversationServiceDep,
):
    try:
        await service.delete(
            conversation_id=conversation_id,
            user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
