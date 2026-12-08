
import asyncio
import os

from sqlalchemy import select

from ai_sales_agent.core.security import hash_password
from ai_sales_agent.db.role import Role
from ai_sales_agent.db.user import User
from ai_sales_agent.db.session import AsyncSessionLocal


async def seed_admin() -> None:
    email = os.getenv("BOOTSTRAP_ADMIN_EMAIL")
    full_name = os.getenv("BOOTSTRAP_ADMIN_FULL_NAME")
    password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD")

    if not all([email, full_name, password]):
        raise RuntimeError(
            "Admin bootstrap environment variables are required."
        )

    if len(password) < 8:
        raise ValueError("Admin password must be at least 8 characters.")

    async with AsyncSessionLocal() as session:
        async with session.begin():

            role_result = await session.execute(
                select(Role).where(Role.name == "admin")
            )
            admin_role = role_result.scalar_one_or_none()

            if admin_role is None:
                raise RuntimeError(
                    "Admin role not found. Seed roles first."
                )

            user_result = await session.execute(
                select(User).where(User.email == email)
            )
            existing_user = user_result.scalar_one_or_none()

            if existing_user:
                existing_user.role_id = admin_role.id

                print(f"Existing user promoted to admin: {email}")

            else:
                admin = User(
                    email=email,
                    full_name=full_name,
                    hashed_password=hash_password(password),
                    role_id=admin_role.id,
                )

                session.add(admin)

                print(f"Admin user created: {email}")

    print("Admin bootstrap completed successfully.")


if __name__ == "__main__":
    asyncio.run(seed_admin())
