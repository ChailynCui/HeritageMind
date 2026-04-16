from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only

from models.corrections import Correction
from models.favorites import Favorite
from models.project_timeline import ProjectTimeline
from models.project_views import ProjectView
from models.projects import Project
from models.stories import Story
from models.users import User


async def list_projects(
    db: AsyncSession,
    *,
    category: str | None,
    region: str | None,
    keyword: str | None,
    page: int,
    size: int,
) -> tuple[int, list[Project]]:
    conditions = []
    if category:
        conditions.append(Project.category == category)
    if region:
        conditions.append(Project.region.like(f"%{region}%"))
    if keyword:
        conditions.append(Project.name.like(f"%{keyword}%"))

    total_stmt = select(func.count()).select_from(Project).where(*conditions)
    total_result = await db.execute(total_stmt)
    total = int(total_result.scalar_one())

    offset = (page - 1) * size

    list_stmt = (
        select(Project)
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
                Project.related_news_count,
                Project.related_news_json,
                Project.view_count,
                Project.created_at,
                Project.updated_at,
            )
        )
        .where(*conditions)
        .order_by(Project.id.asc())
        .offset(offset)
        .limit(size)
    )
    list_result = await db.execute(list_stmt)
    projects = list_result.scalars().all()

    return total, projects


async def get_project_by_id(db: AsyncSession, project_id: int) -> Project | None:
    stmt = select(Project).where(Project.id == project_id).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_association_projects(
    db: AsyncSession,
    project_id: int,
    *,
    limit: int = 3,
) -> list[Project] | None:
    """与指定项目 category、region 均相同（region 同为 NULL 视为相同）的其它项目，按 view_count 降序取前 limit 条。项目不存在返回 None。"""
    base = await get_project_by_id(db, project_id)
    if base is None:
        return None
    region_cond = (
        Project.region.is_(None)
        if base.region is None
        else Project.region == base.region
    )
    stmt = (
        select(Project)
        .where(
            Project.id != project_id,
            Project.category == base.category,
            region_cond,
        )
        .order_by(Project.view_count.desc(), Project.id.asc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def list_approved_stories_for_project(
    db: AsyncSession,
    project_id: int,
) -> list[tuple[Story, User]] | None:
    """指定项目下审核通过的用户故事，按 created_at 降序。项目不存在返回 None。"""
    if await get_project_by_id(db, project_id) is None:
        return None
    stmt = (
        select(Story, User)
        .join(User, Story.user_id == User.id)
        .where(Story.project_id == project_id, Story.status == 1)
        .order_by(Story.created_at.desc())
    )
    result = await db.execute(stmt)
    return list(result.all())


async def record_project_view(
    db: AsyncSession,
    project_id: int,
    user_id: int,
) -> bool:
    """写入 project_views，并将 projects.view_count 加 1。项目不存在返回 False。"""
    project = await get_project_by_id(db, project_id)
    if project is None:
        return False
    db.add(ProjectView(project_id=project_id, user_id=user_id))
    await db.execute(
        update(Project)
        .where(Project.id == project_id)
        .values(view_count=Project.view_count + 1)
    )
    await db.flush()
    return True


async def is_project_favorited(
    db: AsyncSession,
    user_id: int,
    project_id: int,
) -> bool:
    stmt = (
        select(Favorite.id)
        .where(Favorite.user_id == user_id, Favorite.project_id == project_id)
        .limit(1)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None


async def list_approved_correction_usernames(
    db: AsyncSession,
    project_id: int,
) -> list[str]:
    stmt = (
        select(User.username)
        .join(Correction, Correction.user_id == User.id)
        .where(Correction.project_id == project_id, Correction.status == 1)
        .group_by(Correction.user_id, User.username)
        .order_by(User.username.asc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def list_project_timeline(
    db: AsyncSession,
    project_id: int,
) -> list[ProjectTimeline] | None:
    """指定项目的时间轴节点，按 id 升序。项目不存在返回 None。"""
    if await get_project_by_id(db, project_id) is None:
        return None
    stmt = (
        select(ProjectTimeline)
        .where(ProjectTimeline.project_id == project_id)
        .order_by(ProjectTimeline.id.asc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
