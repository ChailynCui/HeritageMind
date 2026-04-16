from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class TargetMode(str, Enum):
    STYLED_REWRITE = "styled_rewrite"


@dataclass(slots=True)
class GenerationRequest:
    source_id: str
    topic: str
    source_title: str
    source_text: str
    source_url: str
    instruction: str = ""
    edit_instruction: str = ""
    style_profile: str = ""
    style_instruction: str = ""
    export_platform: str = ""
    category: str = ""
    region: str = ""
    publish_time: str = ""
    declare_area: str = ""
    protect_unit: str = ""
    keywords: list[str] = field(default_factory=list)
    focus: list[str] = field(default_factory=list)
    locked_facts: list[str] = field(default_factory=list)
    target_mode: TargetMode = TargetMode.STYLED_REWRITE
    style: str = "通俗、生动"
    audience: str = "大众"
    max_chars: int | None = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["target_mode"] = self.target_mode.value
        return data


@dataclass(slots=True)
class ExtractedFacts:
    core_facts: list[str]
    historical_info: list[str]
    process_steps: list[str]
    highlights: list[str]
    risk_flags: list[str]
    source_quotes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class GenerationPlan:
    audience: str
    goal: str
    angle: str
    outline: list[dict[str, str]]
    must_keep_facts: list[str]
    emphasis_points: list[str]
    tone: str
    length_hint: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class WorkflowResult:
    request: GenerationRequest
    extracted: ExtractedFacts
    plan: GenerationPlan
    output: dict[str, Any]
    validation: dict[str, Any] | None = None


@dataclass(slots=True)
class EvaluationReport:
    fact_retention: float
    focus_coverage: float
    style_match: float
    structure_compliance: float
    overall: float
    details: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ModeSpec:
    mode: TargetMode
    display_name: str
    audience: str
    goal: str
    structure: list[str]
    required_fields: list[str]
    field_guidance: dict[str, str]
    forbidden: list[str]
    length_hint: str
    style_hint: str

    def schema_summary(self) -> dict[str, Any]:
        return {
            "mode": self.mode.value,
            "required_fields": self.required_fields,
            "field_guidance": self.field_guidance,
        }
