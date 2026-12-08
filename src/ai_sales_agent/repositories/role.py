
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sales_agent.db.role import Role


class RoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_name(self, name: str) -> Role | None:
        statement = select(Role).where(Role.name == name)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_by_id(self, role_id: int) -> Role | None:
        statement = select(Role).where(Role.id == role_id)

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()
