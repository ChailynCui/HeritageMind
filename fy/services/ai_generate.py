from __future__ import annotations

import asyncio
from dataclasses import dataclass

from models.projects import Project
from services.model_capability.adapter import build_generation_request, resolve_style_profile
from services.model_capability.config import load_llm_settings
from services.model_capability.llm_api import OpenAICompatibleLLMClient
from services.model_capability.local_model import load_local_generator


@dataclass(slots=True)
class GenerateContentResult:
    generated_content: str
    provider: str
    generation_style: str


async def generate_content(
    *,
    project: Project,
    generation_style: str,
    prompt: str,
    source_content: str | None = None,
    max_chars: int | None = None,
) -> GenerateContentResult:
    use_previous_version = bool(str(source_content or "").strip())
    style_label, _ = resolve_style_profile(generation_style)
    request = build_generation_request(
        project=project,
        prompt=prompt,
        generation_type="风格改写",
        style="自然、生动、适合前端展示",
        style_profile=style_label or generation_style,
        text=source_content,
        max_chars=max_chars,
    )

    local_generator = load_local_generator()
    if local_generator is not None:
        generated_text = await asyncio.to_thread(
            local_generator.generate,
            request,
            _build_generation_prompt(request, use_previous_version=use_previous_version),
        )
        generated_text = _trim_generated_text(generated_text, request.max_chars)
        return GenerateContentResult(
            generated_content=generated_text,
            provider=f"local:{local_generator.source}",
            generation_style=request.style_profile or generation_style,
        )

    settings = load_llm_settings()
    if settings:
        client = OpenAICompatibleLLMClient(settings)
        generated_text = await asyncio.to_thread(
            client.complete_text,
            system_prompt=_build_system_prompt(),
            user_prompt=_build_generation_prompt(request, use_previous_version=use_previous_version),
        )
        provider = "openai-compatible"
    else:
        generated_text = _build_demo_content(request)
        provider = "demo"

    generated_text = _trim_generated_text(generated_text, request.max_chars)
    return GenerateContentResult(
        generated_content=generated_text,
        provider=provider,
        generation_style=request.style_profile or generation_style,
    )


def _trim_generated_text(text: str, max_chars: int | None) -> str:
    cleaned = str(text or "").strip()
    if max_chars and len(cleaned) > max_chars:
        return cleaned[:max_chars]
    return cleaned


def _build_system_prompt() -> str:
    return (
        "你是一名中文非物质文化遗产内容改写助手。"
        "你的任务是基于给定资料改写出适合前端展示的成品文案。"
        "必须忠于原始资料，不得编造不存在的历史、人物、地点、技艺细节或传承故事。"
        "输出纯中文正文，不要输出 JSON、Markdown、标题解释、步骤说明、提示语或括号备注。"
    )


def _build_generation_prompt(request, *, use_previous_version: bool) -> str:
    lines = [
        "请根据下面提供的内容完成一次风格改写。",
        "",
        f"项目名称：{request.topic}",
        f"项目类别：{request.category or '未提供'}",
        f"所属地区：{request.region or '未提供'}",
        f"申报地区或单位：{request.declare_area or '未提供'}",
        f"保护单位：{request.protect_unit or '未提供'}",
        f"公布时间：{request.publish_time or '未提供'}",
        f"改写风格：{request.style_profile or request.style}",
        f"风格说明：{request.style_instruction or '语言自然、生动，有传播感'}",
    ]
    if use_previous_version:
        lines.append("改写模式：基于用户上一版内容继续改写，不要回退成项目原始介绍。")
    if request.instruction:
        lines.append(f"补充要求：{request.instruction}")
    if request.max_chars:
        lines.append(f"字数要求：尽量控制在 {request.max_chars} 字以内。")
    lines.extend(
        [
            "",
            "写作要求：",
            "1. 保留项目核心事实，不能杜撰。",
            "2. 如果提供的是上一版改写内容，就在上一版基础上继续优化，而不是完全另起一版。",
            "3. 语言要自然流畅，像可以直接展示给用户看的成品文案。",
            "4. 重点突出文化价值、地域特色和传承意义。",
            "5. 不要写“根据资料”“以下是改写内容”这类说明。",
            "6. 输出 1 段到 3 段正文即可，不要使用 JSON 或项目符号。",
            "",
            "待改写内容：",
            request.source_text or request.topic,
        ]
    )
    return "\n".join(lines)


def _build_demo_content(request) -> str:
    facts = [fact.split("：", 1)[-1] for fact in request.locked_facts[:3] if "：" in fact]
    summary = "，".join(item for item in facts if item)
    content = (
        f"{request.topic}并不是停留在资料里的静态名称，它承载着{summary}等真实而具体的文化信息。"
        f"用{request.style_profile or '自然改写'}的方式重新讲述时，更能看见它背后的地域气质、历史积淀与传承价值，"
        "也更容易让今天的读者在更短的阅读时间里真正理解这项非遗为什么值得被记住、被继续讲下去。"
    )
    if request.instruction:
        content += f" 这次改写还特别按照“{request.instruction}”做了表达收束，让整体更适合直接展示。"
    return content
