
from typing import Annotated

from fastapi import Depends

from ai_sales_agent.db.dependencies import SessionDep
from ai_sales_agent.repositories.user import UserRepository
from ai_sales_agent.repositories.role import RoleRepository
from ai_sales_agent.services.auth import AuthService


def get_auth_service(session: SessionDep) -> AuthService:
    users = UserRepository(session)
    roles = RoleRepository(session)

    return AuthService(
        users=users,
        roles=roles,
    )


AuthServiceDep = Annotated[
    AuthService,
    Depends(get_auth_service),
]

