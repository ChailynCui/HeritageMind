from __future__ import annotations

from typing import Any

from .prompts import MODE_SPECS
from .schemas import EvaluationReport, GenerationRequest


def evaluate_generation_output(request: GenerationRequest, output: dict[str, Any]) -> EvaluationReport:
    spec = MODE_SPECS[request.target_mode]
    combined_text = _flatten_output(output)

    fact_hits = [fact for fact in request.locked_facts if fact and fact in combined_text]
    focus_hits = [focus for focus in request.focus if focus and focus in combined_text]
    present_fields = [field for field in spec.required_fields if _has_value(output.get(field))]

    fact_retention = _ratio(len(fact_hits), len(request.locked_facts))
    focus_coverage = _ratio(len(focus_hits), len(request.focus))
    structure_compliance = _ratio(len(present_fields), len(spec.required_fields))
    style_match = _score_style(request, output, combined_text)
    overall = round(
        fact_retention * 0.35
        + focus_coverage * 0.25
        + style_match * 0.20
        + structure_compliance * 0.20,
        3,
    )

    return EvaluationReport(
        fact_retention=fact_retention,
        focus_coverage=focus_coverage,
        style_match=style_match,
        structure_compliance=structure_compliance,
        overall=overall,
        details={
            "hit_facts": fact_hits,
            "missing_facts": [fact for fact in request.locked_facts if fact not in fact_hits],
            "hit_focus": focus_hits,
            "missing_focus": [focus for focus in request.focus if focus not in focus_hits],
            "missing_fields": [field for field in spec.required_fields if field not in present_fields],
        },
    )


def _score_style(request: GenerationRequest, output: dict[str, Any], combined_text: str) -> float:
    checks = 0
    hits = 0

    style_note = str(output.get("style_note") or "")
    if request.style:
        checks += 1
        tokens = [token.strip() for token in request.style.replace("，", ",").split(",") if token.strip()]
        if any(token in style_note for token in tokens):
            hits += 1

    if request.max_chars:
        checks += 1
        if len(combined_text) <= request.max_chars:
            hits += 1

    checks += 1
    if str(output.get("mode") or "") == request.target_mode.value:
        hits += 1

    checks += 1
    if len(output.get("keywords") or []) > 0:
        hits += 1

    return _ratio(hits, checks)


def _flatten_output(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return " ".join(_flatten_output(v) for v in value.values())
    if isinstance(value, list):
        return " ".join(_flatten_output(item) for item in value)
    return str(value)


def _has_value(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, (str, list, dict)):
        return bool(value)
    return True


def _ratio(hit: int, total: int) -> float:
    if total <= 0:
        return 1.0
    return round(hit / total, 3)
