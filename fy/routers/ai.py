import asyncio
import time
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import AsyncSessionLocal, get_database
from crud.ai import (
    get_project_for_generation,
    list_generated_contents_by_user,
    project_exists,
    save_generated_content,
)
from schemas.ai import (
    AiChatData,
    AiChatRequest,
    AiChatSourceItem,
    AiGenerateData,
    AiGenerateRequest,
    GeneratedContentListItem,
    GeneratedContentListResponse,
    SavedGeneratedContentData,
    SaveGeneratedContentRequest,
)
from schemas.response import ApiResponse
from services.ai_chat import chat_reply
from services.ai_generate import generate_content

router = APIRouter(prefix="/ai", tags=["ai"])

_RATE_WINDOW_SEC = 60
_RATE_MAX_PER_WINDOW = 20
_rate_lock = asyncio.Lock()
_rate_buckets: dict[int, list[float]] = defaultdict(list)


async def _enforce_rate_limit(user_id: int) -> None:
    async with _rate_lock:
        now = time.monotonic()
        cutoff = now - _RATE_WINDOW_SEC
        bucket = _rate_buckets[user_id]
        bucket[:] = [t for t in bucket if t > cutoff]
        if len(bucket) >= _RATE_MAX_PER_WINDOW:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="生成频率过高",
            )
        bucket.append(now)


@router.post("/generate", response_model=ApiResponse)
async def ai_generate(
    body: AiGenerateRequest,
    db: AsyncSession = Depends(get_database),
):
    await _enforce_rate_limit(body.user_id)
    project = await get_project_for_generation(db, body.project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="非遗项目不存在或 project_id 无效",
        )
    generated = await generate_content(
        project=project,
        generation_style=body.generation_style,
        prompt=body.prompt,
        source_content=body.source_content,
        max_chars=body.max_chars,
    )
    return ApiResponse(
        code=200,
        message="success",
        data=AiGenerateData(
            generated_content=generated.generated_content,
            provider=generated.provider,
            generation_style=generated.generation_style,
        ),
    )


@router.post("/generated-contents", response_model=ApiResponse)
async def save_generated_contents(
    body: SaveGeneratedContentRequest,
    db: AsyncSession = Depends(get_database),
):
    if not await project_exists(db, body.project_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="非遗项目不存在或 project_id 无效",
        )
    try:
        row = await save_generated_content(
            db,
            user_id=body.user_id,
            project_id=body.project_id,
            generation_type=body.generation_type,
            content=body.content,
        )
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户不存在或数据违反外键约束",
        ) from None
    return ApiResponse(
        code=200,
        message="保存成功",
        data=SavedGeneratedContentData(
            content_id=row.id,
            user_id=row.user_id,
            project_id=row.project_id,
            content=row.content,
            generation_type=row.generation_type,
            created_at=row.created_at,
            updated_at=row.updated_at,
        ),
    )


@router.get("/generated-contents", response_model=ApiResponse)
async def get_generated_contents(
    user_id: int = Query(..., ge=1),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100, alias="pageSize"),
    project_name_camel: str | None = Query(default=None, alias="projectName"),
    generation_type_camel: str | None = Query(
        default=None, alias="generationType"
    ),
    db: AsyncSession = Depends(get_database),
):
    project_name = project_name_camel
    generation_type = generation_type_camel

    total, rows = await list_generated_contents_by_user(
        db,
        user_id,
        page=page,
        page_size=page_size,
        project_name=project_name,
        generation_type=generation_type,
    )
    data = [
        GeneratedContentListItem(
            content_id=content.id,
            project_id=content.project_id,
            project_name=project.name,
            generation_type=content.generation_type,
            content=content.content,
            created_at=content.created_at,
            updated_at=content.updated_at,
        )
        for content, project in rows
    ]
    has_more = total > page * page_size
    return ApiResponse(
        code=200,
        message="success",
        data=GeneratedContentListResponse(
            list=data,
            total=total,
            has_more=has_more,
        ),
    )


@router.post("/chat", response_model=ApiResponse)
async def ai_chat(body: AiChatRequest):
    payload = [m.model_dump() for m in body.messages]
    db: AsyncSession | None = None
    if body.use_rag or body.project_id is not None:
        async with AsyncSessionLocal() as session:
            db = session
            result = await chat_reply(
                messages=payload,
                db=db,
                project_id=body.project_id,
                use_rag=body.use_rag,
                top_k=body.top_k,
                use_web_search=body.use_web_search,
                web_search_top_k=body.web_search_top_k,
            )
    else:
        result = await chat_reply(
            messages=payload,
            project_id=body.project_id,
            use_rag=body.use_rag,
            top_k=body.top_k,
            use_web_search=body.use_web_search,
            web_search_top_k=body.web_search_top_k,
        )
    return ApiResponse(
        code=200,
        message="success",
        data=AiChatData(
            reply=result.reply,
            provider=result.provider,
            sources=[
                AiChatSourceItem(
                    source_type=source.source_type,
                    title=source.title,
                    url=source.url,
                    project_id=source.project_id,
                    project_name=source.project_name,
                    category=source.category,
                    region=source.region,
                    publish_time=source.publish_time,
                    snippet=source.snippet,
                )
                for source in result.sources
            ],
        ),
    )
