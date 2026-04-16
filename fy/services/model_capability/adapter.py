from __future__ import annotations

import re
from typing import Iterable

from models.projects import Project

from .schemas import GenerationRequest, TargetMode


STYLE_PROFILES: dict[str, dict[str, str]] = {
    "种草笔记风": {
        "label": "种草笔记风",
        "instruction": "适合生成分享到朋友圈或社交媒体的文字，语气轻快，善用表情符号和感叹号，但不要堆砌。",
    },
    "治愈暖心风": {
        "label": "治愈暖心风",
        "instruction": "适合午后阅读、个人心情分享或极简海报，文字细腻柔和，带一点散文诗般的叙述。",
    },
    "幽默段子风": {
        "label": "幽默段子风",
        "instruction": "吸引年轻群体，用现代梗和轻松表达解释传统古法非遗，避免轻浮失真。",
    },
    "深夜电台风": {
        "label": "深夜电台风",
        "instruction": "适合播客文案或短视频配音脚本，注重环境描写、情感共鸣和画面感。",
    },
    "平行时空风": {
        "label": "平行时空风",
        "instruction": "适合穿越向的沉浸式表达，可用第一人称视角增强代入感，但事实必须准确。",
    },
    "纪录片解说风": {
        "label": "纪录片解说风",
        "instruction": "适合高品质短片制作或正式汇报展示，庄重而不失深情，措辞严谨宏大。",
    },
    "科普百科风": {
        "label": "科普百科风",
        "instruction": "降低认知门槛，让用户不仅看到非遗是什么，也能理解背后的原理与演进逻辑。",
    },
    "童话冒险风": {
        "label": "童话冒险风",
        "instruction": "适合儿童绘本文字，将非遗元素赋予生命，编写成适合孩子听的冒险故事。",
    },
}

STYLE_ALIASES = {
    "种草": "种草笔记风",
    "暖心": "治愈暖心风",
    "治愈": "治愈暖心风",
    "幽默": "幽默段子风",
    "段子": "幽默段子风",
    "电台": "深夜电台风",
    "穿越": "平行时空风",
    "纪录片": "纪录片解说风",
    "百科": "科普百科风",
    "童话": "童话冒险风",
    "冒险": "童话冒险风",
}

EXPORT_PLATFORM_HINTS = {
    "douyin": "适合抖音发布，开头要快，表达更抓人。",
    "xiaohongshu": "适合小红书发布，语言更生活化、更有分享感。",
    "wechat": "适合朋友圈或公众号发布，结构要完整耐读。",
    "bilibili": "适合B站发布，信息量可以略高，叙述更完整。",
}


def resolve_target_mode(_: str | None = None) -> TargetMode:
    return TargetMode.STYLED_REWRITE


def resolve_style_profile(style_profile: str | None) -> tuple[str, str]:
    raw = _clean_text(style_profile)
    if not raw:
        return "", ""
    if raw in STYLE_PROFILES:
        profile = STYLE_PROFILES[raw]
        return profile["label"], profile["instruction"]
    alias = STYLE_ALIASES.get(raw)
    if alias and alias in STYLE_PROFILES:
        profile = STYLE_PROFILES[alias]
        return profile["label"], profile["instruction"]
    return raw, raw


def build_generation_request(
    *,
    project: Project,
    prompt: str,
    generation_type: str,
    style: str | None,
    style_profile: str | None = None,
    edit_instruction: str | None = None,
    text: str | None = None,
    audience: str | None = None,
    export_platform: str | None = None,
    max_chars: int | None = None,
    keywords: list[str] | None = None,
    focus: list[str] | None = None,
) -> GenerationRequest:
    topic = _clean_text(project.title or project.name)
    source_text = _clean_text(text or project.content)
    category = _clean_text(project.category)
    region = _clean_text(project.region)
    declare_area = _clean_text(project.declare_area)
    protect_unit = _clean_text(project.protect_unit)
    style_label, style_instruction = resolve_style_profile(style_profile)
    export_value = _clean_text(export_platform).lower()

    merged_keywords = _unique_non_empty(
        list(keywords or [])
        + [topic, category, region, declare_area, style_label]
        + _extract_keywords(source_text)
    )[:8]

    merged_focus = _unique_non_empty(list(focus or []) + ["历史渊源", "文化价值", "传承意义"])
    if export_value in EXPORT_PLATFORM_HINTS:
        merged_focus = _unique_non_empty(merged_focus + [EXPORT_PLATFORM_HINTS[export_value]])
    merged_focus = merged_focus[:6]

    locked_facts = _unique_non_empty(
        [
            f"项目名称：{topic}" if topic else "",
            f"类别：{category}" if category else "",
            f"公布时间：{project.publish_time}" if project.publish_time else "",
            f"所属地区：{region}" if region else "",
            f"申报地区或单位：{declare_area}" if declare_area else "",
            f"保护单位：{protect_unit}" if protect_unit else "",
            f"项目编号：{project.project_code}" if project.project_code else "",
        ]
    )

    final_style = _clean_text(style) or "通俗、生动"
    if style_label:
        final_style = f"{final_style}；{style_label}"

    return GenerationRequest(
        source_id=str(project.id),
        topic=topic or f"项目{project.id}",
        source_title=topic or f"项目{project.id}",
        source_text=source_text,
        source_url="",
        instruction=_clean_text(prompt),
        edit_instruction=_clean_text(edit_instruction),
        style_profile=style_label,
        style_instruction=style_instruction,
        export_platform=export_value,
        category=category,
        region=region,
        publish_time=_clean_text(project.publish_time),
        declare_area=declare_area,
        protect_unit=protect_unit,
        keywords=merged_keywords,
        focus=merged_focus,
        locked_facts=locked_facts,
        target_mode=resolve_target_mode(generation_type),
        style=final_style,
        audience=_clean_text(audience) or "大众",
        max_chars=max_chars,
    )


def _extract_keywords(source_text: str) -> list[str]:
    pieces = re.split(r"[，。；、\s\n]+", source_text)
    return [piece for piece in pieces if 1 < len(piece) <= 8][:10]


def _clean_text(value: str | None) -> str:
    text = str(value or "")
    text = text.replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def _unique_non_empty(values: Iterable[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for raw in values:
        value = _clean_text(raw)
        if not value or value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result
