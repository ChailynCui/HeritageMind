import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_database
from crud.explore import (
    get_project_by_id,
    is_project_favorited,
    list_approved_correction_usernames,
    list_approved_stories_for_project,
    list_association_projects,
    list_project_timeline,
    list_projects,
    record_project_view,
)
from schemas.explore import (
    AssociationProjectItem,
    ProjectDetailResponse,
    ProjectItemResponse,
    ProjectListResponse,
    ProjectStoryItem,
    ProjectTimelineResponse,
    RecordProjectViewData,
    RecordProjectViewRequest,
    RelatedNewsItem,
    TimelineItem,
)
from schemas.response import ApiResponse

router = APIRouter(prefix="/explore", tags=["explore"])


def _parse_related_news_json(raw: str | None) -> list[RelatedNewsItem]:
    if raw is None or not str(raw).strip():
        return []
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    out: list[RelatedNewsItem] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        title = item.get("title")
        url = item.get("url")
        if isinstance(title, str) and isinstance(url, str):
            out.append(RelatedNewsItem(title=title, url=url))
    return out


@router.get("/projects", response_model=ApiResponse)
async def get_projects(
    category: str | None = Query(default=None),
    region: str | None = Query(default=None),
    keyword: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100, alias="pageSize"),
    db: AsyncSession = Depends(get_database),
):
    total, projects = await list_projects(
        db,
        category=category,
        region=region,
        keyword=keyword,
        page=page,
        size=page_size,
    )
    items = [ProjectItemResponse.model_validate(p) for p in projects]
    has_more = total > page * page_size
    return ApiResponse(
        code=200,
        message="success",
        data=ProjectListResponse(list=items, total=total, has_more=has_more),
    )


@router.get("/{project_id}/associations", response_model=ApiResponse)
async def get_project_associations(
    project_id: int,
    db: AsyncSession = Depends(get_database),
):
    rows = await list_association_projects(db, project_id, limit=3)
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    data = [
        AssociationProjectItem(
            id=p.id,
            name=p.name,
            image=p.image,
            category=p.category,
            region=p.region,
        )
        for p in rows
    ]
    return ApiResponse(code=200, message="success", data=data)


@router.get("/{project_id}/stories", response_model=ApiResponse)
async def get_project_stories(
    project_id: int,
    db: AsyncSession = Depends(get_database),
):
    rows = await list_approved_stories_for_project(db, project_id)
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    data = [
        ProjectStoryItem(
            id=story.id,
            content=story.content,
            publisher_name=(
                user.username if story.is_public == 0 else "匿名用户"
            ),
            created_at=story.created_at,
        )
        for story, user in rows
    ]
    return ApiResponse(code=200, message="success", data=data)


@router.post("/{project_id}/view", response_model=ApiResponse)
async def post_project_view(
    project_id: int,
    body: RecordProjectViewRequest,
    db: AsyncSession = Depends(get_database),
):
    try:
        ok = await record_project_view(db, project_id, body.user_id)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户不存在或数据违反外键约束",
        ) from None
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    return ApiResponse(
        code=200,
        message="浏览记录成功",
        data=RecordProjectViewData(project_id=project_id, user_id=body.user_id),
    )


@router.get("/{project_id}", response_model=ApiResponse)
async def get_project_detail(
    project_id: int,
    user_id: int = Query(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    favorited = await is_project_favorited(db, user_id, project_id)
    corrector_names = await list_approved_correction_usernames(db, project_id)
    related_news = _parse_related_news_json(project.related_news_json)
    return ApiResponse(
        code=200,
        message="success",
        data=ProjectDetailResponse(
            id=project.id,
            project_seq=project.project_seq,
            project_code=project.project_code,
            name=project.name,
            title=project.title,
            category=project.category,
            publish_time=project.publish_time,
            type=project.type,
            region=project.region,
            declare_area=project.declare_area,
            protect_unit=project.protect_unit,
            image=project.image,
            content=project.content,
            related_news_count=project.related_news_count,
            related_news=related_news,
            is_favorited=favorited,
            approved_corrector_names=corrector_names,
        ),
    )


@router.get("/{project_id}/timeline", response_model=ApiResponse)
async def get_project_timeline(
    project_id: int,
    db: AsyncSession = Depends(get_database),
):
    rows = await list_project_timeline(db, project_id)
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    data = ProjectTimelineResponse(
        project_id=project_id,
        timeline=[
            TimelineItem(
                id=item.id,
                event_time=item.event_time,
                event_content=item.event_content,
                source_url=item.source_url,
            )
            for item in rows
        ],
    )
    return ApiResponse(code=200, message="success", data=data)
