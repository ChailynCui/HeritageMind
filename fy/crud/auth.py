from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.users import User
from services.password_hash import hash_password


async def get_user_by_phone(db: AsyncSession, phone: str) -> User | None:
    stmt = select(User).where(User.phone == phone).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    stmt = select(User).where(User.id == user_id).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_registered_user(
    db: AsyncSession,
    *,
    phone: str,
    password: str,
    username: str,
    gender: int,
) -> User:
    user = User(
        phone=phone,
        password=hash_password(password),
        username=username,
        gender=gender,
        role=0,
        status=0,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user
