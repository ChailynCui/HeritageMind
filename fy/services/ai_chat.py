from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only

from models.projects import Project
from services.model_capability.config import load_llm_settings
from services.model_capability.llm_api import OpenAICompatibleLLMClient
from services.web_search import TavilySearchClient, load_web_search_settings

_DEFAULT_TOP_K = 3
_MAX_TOP_K = 5
_RAG_MAX_CONTEXT_CHARS = 5000
_SNIPPET_LENGTH = 180
_STOP_TERMS = {
    "介绍",
    "请问",
    "什么",
    "怎么",
    "一下",
    "这个",
    "那个",
    "为什么",
    "哪些",
    "关于",
    "可以",
    "帮我",
    "看看",
}


@dataclass(slots=True)
class ChatSource:
    source_type: str
    title: str
    snippet: str
    url: str | None = None
    project_id: int | None = None
    project_name: str | None = None
    category: str | None = None
    region: str | None = None
    publish_time: str | None = None


@dataclass(slots=True)
class ChatReplyResult:
    reply: str
    provider: str
    sources: list[ChatSource]


async def chat_reply(
    *,
    messages: list[dict[str, str]],
    db: AsyncSession | None = None,
    project_id: int | None = None,
    use_rag: bool = True,
    top_k: int = _DEFAULT_TOP_K,
    use_web_search: bool = False,
    web_search_top_k: int = _DEFAULT_TOP_K,
) -> ChatReplyResult:
    cleaned_messages = _normalize_messages(messages)
    if not cleaned_messages:
        raise ValueError("messages cannot be empty")

    latest_user_message = _find_latest_user_message(cleaned_messages)
    project_sources: list[ChatSource] = []
    web_sources: list[ChatSource] = []

    if use_rag and db is not None and latest_user_message:
        project_sources = await _retrieve_project_sources(
            db=db,
            query=latest_user_message,
            project_id=project_id,
            top_k=top_k,
        )

    if use_web_search and latest_user_message:
        web_sources = await _retrieve_web_sources(
            query=latest_user_message,
            top_k=web_search_top_k,
        )

    sources = [*project_sources, *web_sources]

    settings = load_llm_settings()
    if settings:
        client = OpenAICompatibleLLMClient(settings)
        system_prompt = _build_system_prompt(sources)
        reply = await asyncio.to_thread(
            client.complete_text,
            system_prompt=system_prompt,
            user_prompt=_build_chat_prompt(cleaned_messages),
        )
        provider = "openai-compatible"
    else:
        reply = _build_demo_reply(
            latest_user_message,
            sources,
            use_web_search=use_web_search,
        )
        provider = "demo"

    return ChatReplyResult(reply=reply, provider=provider, sources=sources)


def _normalize_messages(messages: list[dict[str, str]]) -> list[dict[str, str]]:
    normalized: list[dict[str, str]] = []
    for item in messages:
        role = str(item.get("role") or "").strip()
        content = str(item.get("content") or "").strip()
        if role not in {"user", "assistant"} or not content:
            continue
        normalized.append({"role": role, "content": content})
    return normalized


def _find_latest_user_message(messages: list[dict[str, str]]) -> str:
    for item in reversed(messages):
        if item["role"] == "user":
            return item["content"]
    return ""


def _build_system_prompt(sources: list[ChatSource]) -> str:
    lines = [
        "你是一名中文智能问答助手。",
        "回答时请优先依据参考资料和对话上下文，保持准确、自然、简洁。",
        "如果资料不足以支撑结论，请明确说明“根据当前资料无法确认”，不要编造事实。",
        "如果引用了联网搜索结果，请优先依据给出的标题、摘要和链接对应内容进行表述。",
        "输出纯中文正文，不要输出 JSON、Markdown 代码块或额外格式说明。",
    ]
    if sources:
        lines.extend(
            [
                "",
                "以下是本轮可用的参考资料，请优先基于这些资料回答：",
                _build_source_context(sources),
            ]
        )
    return "\n".join(lines)


def _build_chat_prompt(messages: list[dict[str, str]]) -> str:
    lines = ["下面是用户与助手的对话记录，请结合上下文继续回答最后一个用户问题。", ""]
    for item in messages:
        speaker = "用户" if item["role"] == "user" else "助手"
        lines.append(f"{speaker}：{item['content']}")
    lines.append("")
    lines.append("请直接给出下一轮助手回复。")
    return "\n".join(lines)


async def _retrieve_project_sources(
    *,
    db: AsyncSession,
    query: str,
    project_id: int | None,
    top_k: int,
) -> list[ChatSource]:
    limit = max(1, min(top_k, _MAX_TOP_K))

    if project_id is not None:
        project = await db.get(Project, project_id)
        if project is None:
            return []
        return [_to_project_source(project, query=query)]

    stmt = select(Project).options(
        load_only(
            Project.id,
            Project.name,
            Project.category,
            Project.region,
            Project.publish_time,
            Project.content,
            Project.declare_area,
            Project.protect_unit,
            Project.title,
            Project.view_count,
        )
    )
    result = await db.execute(stmt)
    candidates = list(result.scalars().all())
    ranked = _rank_projects(candidates, query=query)
    return [_to_project_source(item, query=query) for item in ranked[:limit]]


async def _retrieve_web_sources(*, query: str, top_k: int) -> list[ChatSource]:
    settings = load_web_search_settings()
    if settings is None:
        return []

    if settings.provider != "tavily":
        return []

    client = TavilySearchClient(settings)
    try:
        results = await asyncio.to_thread(
            client.search,
            query=query,
            max_results=max(1, min(top_k, _MAX_TOP_K)),
        )
    except RuntimeError:
        return []
    return [
        ChatSource(
            source_type="web",
            title=item.title,
            snippet=item.snippet,
            url=item.url,
        )
        for item in results
    ]


def _rank_projects(projects: list[Project], *, query: str) -> list[Project]:
    terms = _extract_query_terms(query)
    scored: list[tuple[float, int, Project]] = []
    for project in projects:
        score = _score_project(project, query=query, terms=terms)
        if score <= 0:
            continue
        scored.append((score, getattr(project, "view_count", 0) or 0, project))
    scored.sort(key=lambda item: (-item[0], -item[1], item[2].id))
    return [project for _, _, project in scored]


def _score_project(project: Project, *, query: str, terms: list[str]) -> float:
    name = _normalize_text(project.name)
    title = _normalize_text(project.title)
    category = _normalize_text(project.category)
    region = _normalize_text(project.region)
    declare_area = _normalize_text(project.declare_area)
    protect_unit = _normalize_text(project.protect_unit)
    content = _normalize_text(project.content)
    query_text = _normalize_text(query)

    score = 0.0
    if query_text and query_text in name:
        score += 12
    if query_text and query_text in title:
        score += 10
    if query_text and query_text in content:
        score += 6

    for term in terms:
        if term in name:
            score += 8
        if term in title:
            score += 6
        if term in category:
            score += 4
        if term in region:
            score += 4
        if term in declare_area:
            score += 3
        if term in protect_unit:
            score += 3
        if term in content:
            score += 2
    return score


def _extract_query_terms(query: str) -> list[str]:
    tokens: list[str] = []
    compact = _normalize_text(query)
    if len(compact) >= 2:
        tokens.append(compact)

    for token in re.findall(r"[A-Za-z0-9]+|[\u4e00-\u9fff]{2,12}", query):
        cleaned = _normalize_text(token)
        if len(cleaned) < 2 or cleaned in _STOP_TERMS:
            continue
        tokens.append(cleaned)

    if len(compact) >= 4:
        upper = min(len(compact), 10)
        for size in (6, 4, 3, 2):
            if size > upper:
                continue
            for idx in range(0, upper - size + 1):
                tokens.append(compact[idx : idx + size])

    deduped: list[str] = []
    seen: set[str] = set()
    for token in tokens:
        if token in seen:
            continue
        seen.add(token)
        deduped.append(token)
    return deduped[:20]


def _normalize_text(value: str | None) -> str:
    return re.sub(r"\s+", "", str(value or "")).lower()


def _to_project_source(project: Project, *, query: str) -> ChatSource:
    return ChatSource(
        source_type="project",
        title=project.name,
        snippet=_build_snippet(project.content, query=query),
        project_id=project.id,
        project_name=project.name,
        category=project.category,
        region=project.region,
        publish_time=project.publish_time,
    )


def _build_snippet(content: str | None, *, query: str) -> str:
    text = re.sub(r"\s+", " ", str(content or "")).strip()
    if not text:
        return ""

    index = text.find(query.strip())
    if index == -1:
        for term in _extract_query_terms(query):
            found = text.find(term)
            if found != -1:
                index = found
                break

    if index == -1:
        return text[:_SNIPPET_LENGTH]

    start = max(0, index - 40)
    end = min(len(text), index + _SNIPPET_LENGTH)
    return text[start:end]


def _build_source_context(sources: list[ChatSource]) -> str:
    lines: list[str] = []
    total_chars = 0
    for idx, source in enumerate(sources, start=1):
        if source.source_type == "web":
            block = "\n".join(
                [
                    f"[资料{idx}] 类型：联网搜索",
                    f"[资料{idx}] 标题：{source.title}",
                    f"[资料{idx}] 链接：{source.url or '未提供'}",
                    f"[资料{idx}] 摘要：{source.snippet or '未提供'}",
                ]
            )
        else:
            block = "\n".join(
                [
                    f"[资料{idx}] 类型：项目资料",
                    f"[资料{idx}] 项目名称：{source.project_name or source.title}",
                    f"[资料{idx}] 类别：{source.category or '未提供'}",
                    f"[资料{idx}] 地区：{source.region or '未提供'}",
                    f"[资料{idx}] 公布时间：{source.publish_time or '未提供'}",
                    f"[资料{idx}] 内容摘录：{source.snippet or '未提供'}",
                ]
            )
        if total_chars + len(block) > _RAG_MAX_CONTEXT_CHARS:
            break
        lines.append(block)
        total_chars += len(block)
    return "\n\n".join(lines)


def _build_demo_reply(
    latest_user_message: str,
    sources: list[ChatSource],
    *,
    use_web_search: bool,
) -> str:
    web_links = [source.url for source in sources if source.source_type == "web" and source.url]
    if web_links:
        preview = "、".join(web_links[:2])
        return (
            f"当前聊天接口已经支持联网搜索结果透传。你这次的问题是“{latest_user_message}”。"
            f"虽然本地还没有配置大模型，所以我先走了兜底回复，但检索到的可验证链接已经拿到了，比如：{preview}。"
            "只要继续配置 `LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL`，就会由真实模型基于这些网页结果生成回答。"
        )

    if use_web_search:
        return (
            f"当前聊天接口已经预留了联网搜索能力，但本地还没有检测到可用的搜索配置。你这次的问题是“{latest_user_message}”。"
            "如果你希望回答里带可点击验证链接，请在 `.env` 中补上 `WEB_SEARCH_PROVIDER=tavily` 和 `WEB_SEARCH_API_KEY=...`。"
        )

    return (
        "当前聊天接口已经接好了调用入口，但本地还没有检测到可用的大模型配置。"
        f"你刚刚的问题是“{latest_user_message}”。只要在 `.env` 配置好 "
        "`LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL`，这里就会返回真实模型回复。"
    )
