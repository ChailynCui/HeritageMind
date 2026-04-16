from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_database
from crud.admin import (
    create_project,
    get_project_timeline,
    list_admin_corrections,
    list_admin_stories,
    replace_project_timeline,
    review_correction,
    review_story,
    update_project,
)
from dependencies.auth import get_current_admin
from schemas.admin import (
    AdminCorrectionListItem,
    AdminCorrectionsResponseData,
    AdminStoriesResponseData,
    AdminStoryListItem,
    CorrectionReviewRequest,
    CreateProjectData,
    ProjectCreateRequest,
    ProjectTimelineResponse,
    ProjectUpdateRequest,
    StoryReviewRequest,
    UpdateProjectTimelineRequest,
)
from schemas.response import ApiResponse

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(get_current_admin)],
)


@router.post("/projects", response_model=ApiResponse)
async def create_project_api(
    body: ProjectCreateRequest,
    db: AsyncSession = Depends(get_database),
):
    project_id = await create_project(db, body)
    return ApiResponse(
        code=200,
        message="创建成功",
        data=CreateProjectData(project_id=project_id),
    )


@router.put("/projects/{project_id}", response_model=ApiResponse)
async def update_project_api(
    body: ProjectUpdateRequest,
    project_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    ok = await update_project(db, project_id, body)
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    return ApiResponse(code=200, message="更新成功")


@router.get("/projects/{project_id}/timeline", response_model=ApiResponse)
async def get_project_timeline_api(
    project_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    rows = await get_project_timeline(db, project_id)
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    data = ProjectTimelineResponse(project_id=project_id, timeline=rows)
    return ApiResponse(code=200, message="success", data=data)


@router.put("/projects/{project_id}/timeline", response_model=ApiResponse)
async def replace_project_timeline_api(
    body: UpdateProjectTimelineRequest,
    project_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    rows = await replace_project_timeline(db, project_id, body.timeline)
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )
    data = ProjectTimelineResponse(project_id=project_id, timeline=rows)
    return ApiResponse(code=200, message="success", data=data)


@router.get("/corrections", response_model=ApiResponse)
async def get_admin_corrections(
    review_status: int | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    name: str | None = Query(default=None),
    db: AsyncSession = Depends(get_database),
):
    if review_status is not None and review_status not in (0, 1, 2):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="状态参数不合法",
        )

    total, rows = await list_admin_corrections(
        db,
        status=review_status,
        page=page,
        size=size,
        keyword=name,
    )
    items = [
        AdminCorrectionListItem(
            id=correction.id,
            project_id=correction.project_id,
            project_name=project_name,
            content=correction.content,
            user_name=user_name,
            status=correction.status,
            reject_reason=correction.reject_reason,
            created_at=correction.created_at,
        )
        for correction, project_name, user_name in rows
    ]
    data = AdminCorrectionsResponseData(
        total=total,
        page=page,
        size=size,
        items=items,
    )
    return ApiResponse(code=200, message="success", data=data)


@router.post("/corrections/{correction_id}/review", response_model=ApiResponse)
async def review_correction_api(
    body: CorrectionReviewRequest,
    correction_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    if body.status == 2 and not body.reject_reason:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="拒绝原因不能为空",
        )

    ok = await review_correction(
        db,
        correction_id=correction_id,
        status=body.status,
        reject_reason=body.reject_reason,
    )
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="纠错记录不存在",
        )

    return ApiResponse(code=200, message="审核成功")


@router.get("/stories", response_model=ApiResponse)
async def get_admin_stories(
    review_status: int | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    keyword: str | None = Query(default=None),
    db: AsyncSession = Depends(get_database),
):
    if review_status is not None and review_status not in (0, 1, 2):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="状态参数不合法",
        )

    total, rows = await list_admin_stories(
        db,
        status=review_status,
        page=page,
        size=size,
        keyword=keyword,
    )
    items = [
        AdminStoryListItem(
            id=story.id,
            project_id=story.project_id,
            project_name=project_name,
            content=story.content,
            user_name=user_name,
            is_public=story.is_public,
            status=story.status,
            reject_reason=story.reject_reason,
            created_at=story.created_at,
        )
        for story, project_name, user_name in rows
    ]
    data = AdminStoriesResponseData(
        total=total,
        page=page,
        size=size,
        items=items,
    )
    return ApiResponse(code=200, message="success", data=data)


@router.post("/stories/{story_id}/review", response_model=ApiResponse)
async def review_story_api(
    body: StoryReviewRequest,
    story_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    if body.action == 2 and not body.reject_reason:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="拒绝原因不能为空",
        )

    ok = await review_story(
        db,
        story_id=story_id,
        action=body.action,
        reject_reason=body.reject_reason,
    )
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="故事记录不存在",
        )

    return ApiResponse(code=200, message="审核成功")