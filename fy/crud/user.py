from __future__ import annotations

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only

from models.corrections import Correction
from models.favorites import Favorite
from models.projects import Project
from models.stories import Story
from models.users import User


async def list_favorite_projects(
    db: AsyncSession,
    *,
    user_id: int,
    page: int,
    size: int,
    keyword: str | None,
) -> tuple[int, list[Project]]:
    conditions = [Favorite.user_id == user_id]
    kw = (keyword or "").strip()
    if kw:
        conditions.append(Project.name.like(f"%{kw}%"))

    total_stmt = (
        select(func.count(Favorite.id))
        .select_from(Favorite)
        .join(Project, Favorite.project_id == Project.id)
        .where(*conditions)
    )
    total_result = await db.execute(total_stmt)
    total = int(total_result.scalar_one())

    offset = (page - 1) * size
    list_stmt = (
        select(Project)
        .join(Favorite, Favorite.project_id == Project.id)
        .where(*conditions)
        .options(
            load_only(
                Project.id,
                Project.project_seq,
                Project.project_code,
                Project.name,
                Project.title,
                Project.category,
                Project.publish_time,
                Project.type,
                Project.region,
                Project.declare_area,
                Project.protect_unit,
                Project.image,
                Project.content,
            )
        )
        .order_by(Favorite.id.desc())
        .offset(offset)
        .limit(size)
    )
    list_result = await db.execute(list_stmt)
    projects = list(list_result.scalars().all())
    return total, projects


async def add_favorite(db: AsyncSession, user_id: int, project_id: int) -> None:
    db.add(Favorite(user_id=user_id, project_id=project_id))
    await db.flush()


async def remove_favorite(db: AsyncSession, user_id: int, project_id: int) -> bool:
    stmt = delete(Favorite).where(
        Favorite.user_id == user_id, Favorite.project_id == project_id
    )
    result = await db.execute(stmt)
    return (result.rowcount or 0) > 0


async def create_correction(
    db: AsyncSession,
    user_id: int,
    project_id: int,
    content: str,
) -> tuple[Correction, str]:
    correction = Correction(
        project_id=project_id,
        user_id=user_id,
        content=content,
        status=0,
    )
    db.add(correction)
    await db.commit()
    await db.refresh(correction)

    stmt = select(User.username).where(User.id == user_id).limit(1)
    result = await db.execute(stmt)
    username = result.scalar_one()

    return correction, username


async def create_story(
    db: AsyncSession,
    user_id: int,
    project_id: int,
    content: str,
    is_public: int,
) -> tuple[Story, str]:
    story = Story(
        project_id=project_id,
        user_id=user_id,
        content=content,
        is_public=is_public,
        status=0,
    )
    db.add(story)
    await db.commit()
    await db.refresh(story)

    stmt = select(User.username).where(User.id == user_id).limit(1)
    result = await db.execute(stmt)
    username = result.scalar_one()
    publisher_name = username if is_public == 0 else "匿名用户"

    return story, publisher_name


async def list_user_corrections(
    db: AsyncSession,
    *,
    user_id: int,
    page: int,
    size: int,
    status: int | None,
) -> tuple[int, list[tuple[Correction, str]]]:
    conditions = [Correction.user_id == user_id]
    if status is not None:
        conditions.append(Correction.status == status)

    total_stmt = (
        select(func.count(Correction.id))
        .select_from(Correction)
        .join(Project, Project.id == Correction.project_id)
        .where(*conditions)
    )
    total_result = await db.execute(total_stmt)
    total = int(total_result.scalar_one())

    offset = (page - 1) * size
    list_stmt = (
        select(Correction, Project.name)
        .join(Project, Project.id == Correction.project_id)
        .where(*conditions)
        .order_by(Correction.created_at.desc())
        .offset(offset)
        .limit(size)
    )
    list_result = await db.execute(list_stmt)
    rows = list(list_result.all())

    return total, rows


async def list_user_stories(
    db: AsyncSession,
    *,
    user_id: int,
    page: int,
    size: int,
    status: int | None,
) -> tuple[int, list[tuple[Story, str]]]:
    conditions = [Story.user_id == user_id]
    if status is not None:
        conditions.append(Story.status == status)

    total_stmt = (
        select(func.count(Story.id))
        .select_from(Story)
        .join(Project, Project.id == Story.project_id)
        .where(*conditions)
    )
    total_result = await db.execute(total_stmt)
    total = int(total_result.scalar_one())

    offset = (page - 1) * size
    list_stmt = (
        select(Story, Project.name)
        .join(Project, Project.id == Story.project_id)
        .where(*conditions)
        .order_by(Story.created_at.desc())
        .offset(offset)
        .limit(size)
    )
    list_result = await db.execute(list_stmt)
    rows = list(list_result.all())

    return total, rows
