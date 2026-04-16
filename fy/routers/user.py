from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_database
from crud.explore import get_project_by_id, is_project_favorited
from crud.user import (
    add_favorite,
    create_correction,
    create_story,
    list_favorite_projects,
    list_user_corrections,
    list_user_stories,
    remove_favorite,
)
from schemas.response import ApiResponse
from schemas.user import (
    CorrectionListItem,
    CorrectionCreatedData,
    CorrectionSubmitRequest,
    FavoriteProjectItem,
    StoryListItem,
    StoryCreatedData,
    StorySubmitRequest,
    UserStoriesResponseData,
    UserCorrectionsResponseData,
    UserFavoritesResponseData,
)

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/favorites", response_model=ApiResponse)
async def get_user_favorites(
    user_id: int = Query(..., ge=1),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    name: str | None = Query(default=None),
    db: AsyncSession = Depends(get_database),
):
    keyword = name
    total, projects = await list_favorite_projects(
        db,
        user_id=user_id,
        page=page,
        size=size,
        keyword=keyword,
    )
    items = [FavoriteProjectItem.model_validate(p) for p in projects]
    data = UserFavoritesResponseData(
        total=total,
        page=page,
        size=size,
        projects=items,
    )
    return ApiResponse(code=200, message="success", data=data)


@router.post("/favorites/{project_id}", response_model=ApiResponse)
async def toggle_favorite(
    project_id: int,
    user_id: int = Query(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="非遗项目不存在"
        )

    # 优先执行 delete：若删除成功说明已收藏则“取消收藏”
    removed = await remove_favorite(db, user_id, project_id)
    if removed:
        return ApiResponse(code=200, message="取消收藏成功")

    try:
        await add_favorite(db, user_id, project_id)
        return ApiResponse(code=200, message="收藏成功")
    except IntegrityError:
        # 并发下可能出现 insert 唯一约束冲突：rollback 后回查再做 toggle 语义兜底
        await db.rollback()

        favorited = await is_project_favorited(db, user_id, project_id)
        if favorited:
            await remove_favorite(db, user_id, project_id)
            return ApiResponse(code=200, message="取消收藏成功")

        # 理论上不常见：回查仍未收藏则重试插入
        try:
            await add_favorite(db, user_id, project_id)
            return ApiResponse(code=200, message="收藏成功")
        except IntegrityError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户不存在或数据违反外键约束",
            ) from None


@router.post("/contributions/correction", response_model=ApiResponse)
async def submit_correction(
    body: CorrectionSubmitRequest,
    user_id: int = Query(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    project = await get_project_by_id(db, body.project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )

    try:
        correction, username = await create_correction(
            db,
            user_id=user_id,
            project_id=body.project_id,
            content=body.content,
        )
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户不存在或数据违反外键约束",
        ) from None

    data = CorrectionCreatedData(
        id=correction.id,
        project_id=correction.project_id,
        user_id=correction.user_id,
        content=correction.content,
        status=correction.status,
        reject_reason=correction.reject_reason,
        created_at=correction.created_at,
        username=username,
    )
    return ApiResponse(
        code=200,
        message="提交成功，待审核",
        data=data,
    )


@router.get("/corrections", response_model=ApiResponse)
async def get_user_corrections(
    user_id: int = Query(..., ge=1),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    review_status: int | None = Query(default=None, alias="status"),
    db: AsyncSession = Depends(get_database),
):
    if review_status is not None and review_status not in (0, 1, 2):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="状态参数不合法",
        )

    total, rows = await list_user_corrections(
        db,
        user_id=user_id,
        page=page,
        size=size,
        status=review_status,
    )

    items = [
        CorrectionListItem(
            id=correction.id,
            project_id=correction.project_id,
            project_name=project_name,
            content=correction.content,
            status=correction.status,
            reject_reason=correction.reject_reason,
            created_at=correction.created_at,
        )
        for correction, project_name in rows
    ]

    data = UserCorrectionsResponseData(
        total=total,
        page=page,
        size=size,
        items=items,
    )

    return ApiResponse(code=200, message="success", data=data)


@router.get("/stories", response_model=ApiResponse)
async def get_user_stories(
    user_id: int = Query(..., ge=1),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    review_status: int | None = Query(default=None, alias="status"),
    db: AsyncSession = Depends(get_database),
):
    if review_status is not None and review_status not in (0, 1, 2):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="状态参数不合法",
        )

    total, rows = await list_user_stories(
        db,
        user_id=user_id,
        page=page,
        size=size,
        status=review_status,
    )

    items = [
        StoryListItem(
            id=story.id,
            project_id=story.project_id,
            project_name=project_name,
            content=story.content,
            is_public=story.is_public,
            status=story.status,
            reject_reason=story.reject_reason,
            created_at=story.created_at,
        )
        for story, project_name in rows
    ]

    data = UserStoriesResponseData(
        total=total,
        page=page,
        size=size,
        items=items,
    )

    return ApiResponse(code=200, message="success", data=data)


@router.post("/{project_id}/stories", response_model=ApiResponse)
async def submit_story(
    body: StorySubmitRequest,
    project_id: int = Path(..., ge=1),
    user_id: int = Query(..., ge=1),
    db: AsyncSession = Depends(get_database),
):
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="非遗项目不存在",
        )

    try:
        story, publisher_name = await create_story(
            db,
            user_id=user_id,
            project_id=project_id,
            content=body.content,
            is_public=body.is_public,
        )
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户不存在或数据违反外键约束",
        ) from None

    data = StoryCreatedData(
        story_id=story.id,
        project_id=story.project_id,
        user_id=story.user_id,
        content=story.content,
        is_public=story.is_public,
        status=story.status,
        created_at=story.created_at,
        publisher_name=publisher_name,
    )
    return ApiResponse(
        code=200,
        message="提交成功，待审核",
        data=data,
    )
