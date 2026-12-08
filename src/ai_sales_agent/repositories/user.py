
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.db.user import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: int) -> User | None:
        statement = select(User).where(User.id == user_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        self.session.add(user)

        await self.session.flush()

        await self.session.refresh(user)

        return user
