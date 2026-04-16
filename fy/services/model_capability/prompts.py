from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from .schemas import ExtractedFacts, GenerationPlan, GenerationRequest, ModeSpec, TargetMode


@dataclass(frozen=True, slots=True)
class StepCall:
    step: str
    system_prompt: str
    user_prompt: str
    schema_name: str
    payload: dict[str, Any]


MODE_SPECS: dict[TargetMode, ModeSpec] = {
    TargetMode.STYLED_REWRITE: ModeSpec(
        mode=TargetMode.STYLED_REWRITE,
        display_name="风格重构版",
        audience="大众读者",
        goal="基于原始非遗文本，按指定风格生成适合传播和再创作的中文内容",
        structure=["title", "lead", "body", "ending", "retained_facts", "keywords", "style_note"],
        required_fields=["mode", "title", "lead", "body", "ending", "retained_facts", "keywords", "style_note"],
        field_guidance={
            "title": "符合风格调性的标题",
            "lead": "开头导语，快速建立阅读情绪",
            "body": "2-4段正文数组，每段1-3句",
            "ending": "自然收束，可带传播或情感余韵",
            "retained_facts": "必须保留的事实列表",
            "keywords": "3-8个关键词",
            "style_note": "说明采用了什么风格以及呈现方式",
        },
        forbidden=["虚构关键事实", "脱离原始文本过度发挥", "风格强于事实导致内容失真"],
        length_hint="总字数控制在180-500字，可根据风格与平台微调",
        style_hint="通俗、生动、有传播性",
    )
}


def build_step_call(
    step: str,
    request: GenerationRequest,
    *,
    extracted: ExtractedFacts | None = None,
    plan: GenerationPlan | None = None,
    output: dict[str, Any] | None = None,
) -> StepCall:
    if step == "extract":
        return _build_extract_call(request)
    if step == "plan":
        if extracted is None:
            raise ValueError("Plan step requires extracted facts.")
        return _build_plan_call(request, extracted)
    if step == "generate":
        if extracted is None or plan is None:
            raise ValueError("Generate step requires extracted facts and plan.")
        return _build_generate_call(request, extracted, plan)
    if step == "validate":
        if extracted is None or plan is None or output is None:
            raise ValueError("Validate step requires extracted facts, plan, and output.")
        return _build_validate_call(request, extracted, plan, output)
    raise ValueError(f"Unknown step: {step}")


def _build_extract_call(request: GenerationRequest) -> StepCall:
    system_prompt = "你是非遗资料整理助手。请只从输入文本中抽取可验证的信息，不要润色，不要发挥。"
    user_prompt = (
        "请从输入资料中抽取后续生成需要用到的事实，返回 JSON。\n"
        "字段必须包含：core_facts, historical_info, process_steps, highlights, risk_flags, source_quotes。\n"
        "risk_flags 用于标记原文中可能引发误读、重复或扩写风险的位置。"
        f"\n\n输入协议：\n{_json_dump(request.to_dict())}"
    )
    return StepCall(
        step="extract",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        schema_name="ExtractedFacts",
        payload={"request": request.to_dict()},
    )


def _build_plan_call(request: GenerationRequest, extracted: ExtractedFacts) -> StepCall:
    spec = MODE_SPECS[request.target_mode]
    system_prompt = "你是内容策划助手。请基于抽取结果规划写作结构，确保锁定事实被保留。"
    user_prompt = (
        f"目标模式：{spec.display_name}\n"
        f"目标受众：{request.audience}\n"
        f"生成目标：{spec.goal}\n"
        f"结构要求：{', '.join(spec.structure)}\n"
        f"基础风格：{request.style or spec.style_hint}\n"
        f"风格档案：{request.style_profile or '无'}\n"
        f"风格补充：{request.style_instruction or '无'}\n"
        f"用户补充要求：{request.instruction or '无'}\n"
        f"编辑要求：{request.edit_instruction or '无'}\n"
        f"导出平台：{request.export_platform or '未指定'}\n"
        "请返回 JSON，字段必须包含：audience, goal, angle, outline, must_keep_facts, emphasis_points, tone, length_hint。\n"
        "其中 outline 必须是数组，每个元素只允许包含 section 和 purpose。"
        f"\n\n输入协议：\n{_json_dump(request.to_dict())}"
        f"\n\n抽取结果：\n{_json_dump(extracted.to_dict())}"
    )
    return StepCall(
        step="plan",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        schema_name="GenerationPlan",
        payload={"request": request.to_dict(), "extracted": extracted.to_dict()},
    )


def _build_generate_call(request: GenerationRequest, extracted: ExtractedFacts, plan: GenerationPlan) -> StepCall:
    spec = MODE_SPECS[request.target_mode]
    system_prompt = (
        "你是受控内容生成器。请严格遵守输入事实、提纲和输出 JSON 结构。"
        "不能编造，不能遗漏锁定事实，不能输出 JSON 以外的内容。"
    )
    user_prompt = (
        f"目标模式：{spec.display_name}\n"
        f"适用受众：{spec.audience}\n"
        f"生成目标：{spec.goal}\n"
        f"长度要求：{spec.length_hint}\n"
        f"基础风格：{request.style or spec.style_hint}\n"
        f"风格档案：{request.style_profile or '无'}\n"
        f"风格补充：{request.style_instruction or '无'}\n"
        f"用户补充要求：{request.instruction or '无'}\n"
        f"编辑要求：{request.edit_instruction or '无'}\n"
        f"导出平台：{request.export_platform or '未指定'}\n"
        f"禁止项：{', '.join(spec.forbidden)}\n"
        f"输出 JSON 必须包含：{', '.join(spec.required_fields)}\n"
        "硬性约束：mode 必须等于 target_mode；retained_facts 必须逐条原样复制 locked_facts；"
        "keywords 必须从输入 keywords 中挑选；style_note 需要明确说明风格与受众；"
        "正文内容必须覆盖 focus 中的重点，且不能编造输入中没有的信息。\n"
        f"字段说明：\n{_json_dump(spec.field_guidance)}"
        f"\n\n标准化输入：\n{_json_dump(request.to_dict())}"
        f"\n\n事实抽取：\n{_json_dump(extracted.to_dict())}"
        f"\n\n生成规划：\n{_json_dump(plan.to_dict())}"
    )
    return StepCall(
        step="generate",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        schema_name=f"{request.target_mode.value}.json",
        payload={
            "request": request.to_dict(),
            "extracted": extracted.to_dict(),
            "plan": plan.to_dict(),
            "mode_spec": spec.schema_summary(),
        },
    )


def _build_validate_call(request: GenerationRequest, extracted: ExtractedFacts, plan: GenerationPlan, output: dict[str, Any]) -> StepCall:
    spec = MODE_SPECS[request.target_mode]
    system_prompt = "你是生成结果校验器。只判断事实保留、重点覆盖、结构完整和潜在幻觉风险。"
    user_prompt = (
        "请返回 JSON，字段必须包含：passed, fact_retention, focus_coverage, structure_ok, hallucination_risk, notes。\n"
        f"必须校对的字段：{', '.join(spec.required_fields)}"
        f"\n锁定事实：{_json_dump(request.locked_facts)}"
        f"\n重点：{_json_dump(request.focus)}"
        f"\n\n事实抽取：\n{_json_dump(extracted.to_dict())}"
        f"\n\n生成规划：\n{_json_dump(plan.to_dict())}"
        f"\n\n待校验输出：\n{_json_dump(output)}"
    )
    return StepCall(
        step="validate",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        schema_name="ValidationReport",
        payload={
            "request": request.to_dict(),
            "extracted": extracted.to_dict(),
            "plan": plan.to_dict(),
            "output": output,
            "mode_spec": spec.schema_summary(),
        },
    )


def _json_dump(data: dict[str, Any] | list[Any]) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)
