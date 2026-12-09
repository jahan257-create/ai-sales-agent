
from fastapi import APIRouter, HTTPException, status

from ai_sales_agent.db.dependencies_auth import AuthServiceDep
from ai_sales_agent.shemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
)
from ai_sales_agent.auth.dependencies import CurrentUserDep

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    data: RegisterRequest,
    service: AuthServiceDep,
):
    try:
        user = await service.register(
            email=str(data.email),
            full_name=data.full_name,
            password=data.password,
        )

        return UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role_id=user.role_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    service: AuthServiceDep,
):
    try:
        token = await service.login(
            email=str(data.email),
            password=data.password,
        )

        return TokenResponse(access_token=token)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        ) from error
@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    user: CurrentUserDep,
):
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role_id=user.role_id,
    )

