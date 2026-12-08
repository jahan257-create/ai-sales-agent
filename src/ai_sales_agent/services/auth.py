
from ai_sales_agent.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from ai_sales_agent.db.user import User
from ai_sales_agent.repositories.user import UserRepository
from ai_sales_agent.repositories.role import RoleRepository


class AuthService:
    def __init__(
        self,
        users: UserRepository,
        roles: RoleRepository,
    ) -> None:
        self.users = users
        self.roles = roles

    async def register(
        self,
        email: str,
        full_name: str,
        password: str,
    ) -> User:

        existing_user = await self.users.get_by_email(email)

        if existing_user:
            raise ValueError("Email already registered")

        customer_role = await self.roles.get_by_name("customer")

        if customer_role is None:
            raise ValueError("Customer role not found")

        user = User(
            email=email,
            full_name=full_name,
            hashed_password=hash_password(password),
            role_id=customer_role.id,
        )

        return await self.users.create(user)

    async def login(
        self,
        email: str,
        password: str,
    ) -> str:

        user = await self.users.get_by_email(email)

        if user is None:
            raise ValueError("Invalid email or password")

        password_is_valid = verify_password(
            password,
            user.hashed_password,
        )

        if not password_is_valid:
            raise ValueError("Invalid email or password")

        return create_access_token(user.id)
