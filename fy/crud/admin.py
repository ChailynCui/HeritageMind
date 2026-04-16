import json

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.corrections import Correction
from models.projects import Project
from models.project_timeline import ProjectTimeline
from models.stories import Story
from models.users import User
from schemas.admin import ProjectCreateRequest, ProjectUpdateRequest, TimelineUpsertItem


async def create_project(db: AsyncSession, body: ProjectCreateRequest) -> int:
    related_news = [item.model_dump() for item in body.related_news]
    related_news_json = json.dumps(related_news, ensure_ascii=False)

    project = Project(
        project_seq=body.project_seq,
        project_code=body.project_code,
        name=body.name,
        title=body.title,
        category=body.category,
        publish_time=body.publish_time,
        type=body.project_type,
        region=body.region,
        declare_area=body.declare_area,
        protect_unit=body.protect_unit,
        image=body.image,
        content=body.content,
        related_news_count=len(related_news),
        related_news_json=related_news_json,
    )
    db.add(project)
    await db.flush()
    return project.id


async def update_project(
    db: AsyncSession,
    project_id: int,
    body: ProjectUpdateRequest,
) -> bool:
    stmt = select(Project).where(Project.id == project_id).limit(1)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()
    if project is None:
        return False

    payload = body.model_dump(
        by_alias=False,
        exclude_none=True,
        exclude_unset=True,
    )
    payload.pop("related_news_count", None)
    related_news = payload.pop("related_news", None)

    field_map = {
        "project_seq": "project_seq",
        "project_code": "project_code",
        "name": "name",
        "title": "title",
        "category": "category",
        "publish_time": "publish_time",
        "project_type": "type",
        "region": "region",
        "declare_area": "declare_area",
        "protect_unit": "protect_unit",
        "image": "image",
        "content": "content",
    }
    for k, v in payload.items():
        attr = field_map.get(k)
        if attr is not None:
            setattr(project, attr, v)

    if related_news is not None:
        # related_news 已经经过 body.model_dump(exclude_none=True, exclude_unset=True) 变成 list[dict]
        # 这里直接序列化即可，避免 dict 没有 model_dump 导致 500
        project.related_news_json = json.dumps(related_news, ensure_ascii=False)
        project.related_news_count = len(related_news)

    await db.flush()
    return True


async def list_admin_corrections(
    db: AsyncSession,
    *,
    status: int | None,
    page: int,
    size: int,
    keyword: str | None,
) -> tuple[int, list[tuple[Correction, str, str]]]:
    conditions = []
    if status is not None:
        conditions.append(Correction.status == status)

    kw = (keyword or "").strip()
    if kw:
        conditions.append(Project.name.like(f"%{kw}%"))

    total_stmt = (
        select(func.count(Correction.id))
        .select_from(Correction)
        .join(Project, Project.id == Correction.project_id)
        .join(User, User.id == Correction.user_id)
        .where(*conditions)
    )
    total_result = await db.execute(total_stmt)
    total = int(total_result.scalar_one())

    offset = (page - 1) * size
    list_stmt = (
        select(Correction, Project.name, User.username)
        .join(Project, Project.id == Correction.project_id)
        .join(User, User.id == Correction.user_id)
        .where(*conditions)
        .order_by(Correction.created_at.desc())
        .offset(offset)
        .limit(size)
    )
    list_result = await db.execute(list_stmt)
    rows = list(list_result.all())

    return total, rows


async def review_correction(
    db: AsyncSession,
    *,
    correction_id: int,
    status: int,
    reject_reason: str | None,
) -> bool:
    stmt = select(Correction).where(Correction.id == correction_id).limit(1)
    result = await db.execute(stmt)
    correction = result.scalar_one_or_none()
    if correction is None:
        return False

    correction.status = status
    correction.reject_reason = reject_reason if status == 2 else None
    await db.commit()
    return True


async def list_admin_stories(
    db: AsyncSession,
    *,
    status: int | None,
    page: int,
    size: int,
    keyword: str | None,
) -> tuple[int, list[tuple[Story, str, str]]]:
    conditions = []
    if status is not None:
        conditions.append(Story.status == status)

    kw = (keyword or "").strip()
    if kw:
        conditions.append(Project.name.like(f"%{kw}%"))

    total_stmt = (
        select(func.count(Story.id))
        .select_from(Story)
        .join(Project, Project.id == Story.project_id)
        .join(User, User.id == Story.user_id)
        .where(*conditions)
    )
    total_result = await db.execute(total_stmt)
    total = int(total_result.scalar_one())

    offset = (page - 1) * size
    list_stmt = (
        select(Story, Project.name, User.username)
        .join(Project, Project.id == Story.project_id)
        .join(User, User.id == Story.user_id)
        .where(*conditions)
        .order_by(Story.created_at.desc())
        .offset(offset)
        .limit(size)
    )
    list_result = await db.execute(list_stmt)
    rows = list(list_result.all())

    return total, rows


async def review_story(
    db: AsyncSession,
    *,
    story_id: int,
    action: int,
    reject_reason: str | None,
) -> bool:
    stmt = select(Story).where(Story.id == story_id).limit(1)
    result = await db.execute(stmt)
    story = result.scalar_one_or_none()
    if story is None:
        return False

    story.status = action
    story.reject_reason = reject_reason if action == 2 else None
    await db.commit()
    return True


async def get_project_timeline(
    db: AsyncSession,
    project_id: int,
) -> list[ProjectTimeline] | None:
    if await _project_exists(db, project_id) is False:
        return None
    stmt = (
        select(ProjectTimeline)
        .where(ProjectTimeline.project_id == project_id)
        .order_by(ProjectTimeline.id.asc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def replace_project_timeline(
    db: AsyncSession,
    project_id: int,
    timeline_items: list[TimelineUpsertItem],
) -> list[ProjectTimeline] | None:
    if await _project_exists(db, project_id) is False:
        return None

    await db.execute(
        delete(ProjectTimeline).where(ProjectTimeline.project_id == project_id)
    )
    for item in timeline_items:
        db.add(
            ProjectTimeline(
                project_id=project_id,
                event_time=item.event_time,
                event_content=item.event_content,
                source_url=item.source_url,
            )
        )
    await db.flush()
    return await get_project_timeline(db, project_id)


async def _project_exists(db: AsyncSession, project_id: int) -> bool:
    stmt = select(Project.id).where(Project.id == project_id).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None
