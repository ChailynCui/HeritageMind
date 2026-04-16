from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.generated_contents import GeneratedContent
from models.projects import Project


async def get_project_for_generation(db: AsyncSession, project_id: int) -> Project | None:
    stmt = select(Project).where(Project.id == project_id).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def project_exists(db: AsyncSession, project_id: int) -> bool:
    stmt = select(Project.id).where(Project.id == project_id).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None


async def save_generated_content(
    db: AsyncSession,
    *,
    user_id: int,
    project_id: int,
    generation_type: str | None,
    content: str,
) -> GeneratedContent:
    row = GeneratedContent(
        user_id=user_id,
        project_id=project_id,
        generation_type=generation_type,
        content=content,
    )
    db.add(row)
    await db.flush()
    await db.refresh(row)
    return row


async def list_generated_contents_by_user(
    db: AsyncSession,
    user_id: int,
    *,
    page: int,
    page_size: int,
    project_name: str | None = None,
    generation_type: str | None = None,
) -> tuple[int, list[tuple[GeneratedContent, Project]]]:
    """分页查询指定用户生成过的内容，并联表 projects 取 project_name。"""
    conditions = [GeneratedContent.user_id == user_id]
    if project_name:
        conditions.append(Project.name.like(f"%{project_name}%"))
    if generation_type:
        conditions.append(GeneratedContent.generation_type == generation_type)

    join_cond = GeneratedContent.project_id == Project.id

    count_stmt = (
        select(func.count())
        .select_from(GeneratedContent)
        .join(Project, join_cond)
        .where(*conditions)
    )
    total_result = await db.execute(count_stmt)
    total = int(total_result.scalar_one() or 0)

    offset = (page - 1) * page_size
    list_stmt = (
        select(GeneratedContent, Project)
        .join(Project, join_cond)
        .where(*conditions)
        .order_by(GeneratedContent.id.asc())
        .offset(offset)
        .limit(page_size)
    )
    list_result = await db.execute(list_stmt)
    return total, list(list_result.all())
