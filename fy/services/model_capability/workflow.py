from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from .evaluation import evaluate_generation_output
from .prompts import MODE_SPECS, StepCall, build_step_call
from .schemas import ExtractedFacts, GenerationPlan, GenerationRequest, WorkflowResult


class LLMClient(Protocol):
    def complete_json(self, call: StepCall) -> dict[str, Any]:
        ...


@dataclass(slots=True)
class GenerationWorkflow:
    client: LLMClient
    enable_validation: bool = True

    def run(self, request: GenerationRequest) -> WorkflowResult:
        extracted = ExtractedFacts(**self.client.complete_json(build_step_call("extract", request)))
        plan = GenerationPlan(**self.client.complete_json(build_step_call("plan", request, extracted=extracted)))
        output = self.client.complete_json(build_step_call("generate", request, extracted=extracted, plan=plan))
        output = self._enforce_contract(request, output)
        self._validate_output_schema(request, output)

        validation: dict[str, Any] | None = None
        if self.enable_validation:
            validation = self.client.complete_json(
                build_step_call("validate", request, extracted=extracted, plan=plan, output=output)
            )
            validation["heuristic_scores"] = evaluate_generation_output(request, output).to_dict()

        return WorkflowResult(
            request=request,
            extracted=extracted,
            plan=plan,
            output=output,
            validation=validation,
        )

    @staticmethod
    def _validate_output_schema(request: GenerationRequest, output: dict[str, Any]) -> None:
        spec = MODE_SPECS[request.target_mode]
        missing = [field for field in spec.required_fields if field not in output]
        if missing:
            raise ValueError(f"Generated output missing required fields: {', '.join(missing)}")

    @staticmethod
    def _enforce_contract(request: GenerationRequest, output: dict[str, Any]) -> dict[str, Any]:
        normalized = dict(output)
        normalized["mode"] = request.target_mode.value
        normalized["retained_facts"] = list(request.locked_facts)
        normalized["keywords"] = _normalize_keywords(normalized.get("keywords"), request.keywords)
        normalized["style_note"] = _normalize_style_note(normalized.get("style_note"), request)

        if "body" in normalized and isinstance(normalized["body"], str):
            normalized["body"] = [normalized["body"]]
        return normalized


class DemoLLMClient:
    def complete_json(self, call: StepCall) -> dict[str, Any]:
        if call.step == "extract":
            return self._extract(call.payload["request"])
        if call.step == "plan":
            return self._plan(call.payload["request"], call.payload["extracted"])
        if call.step == "generate":
            return self._generate(call.payload["request"], call.payload["extracted"], call.payload["plan"])
        if call.step == "validate":
            return self._validate(call.payload["request"], call.payload["output"], call.payload["mode_spec"])
        raise ValueError(f"Unsupported step: {call.step}")

    @staticmethod
    def _extract(request: dict[str, Any]) -> dict[str, Any]:
        text = str(request.get("source_text") or "")
        segments = [chunk.strip() for chunk in text.splitlines() if chunk.strip()]
        preview = segments[:4] if segments else [text[:120]]
        return {
            "core_facts": request.get("locked_facts", [])[:5],
            "historical_info": request.get("focus", [])[:3],
            "process_steps": preview[:3],
            "highlights": preview[:3],
            "risk_flags": ["原始文本较长，生成时需要防止过度扩写"] if len(text) > 500 else [],
            "source_quotes": preview[:2],
        }

    @staticmethod
    def _plan(request: dict[str, Any], extracted: dict[str, Any]) -> dict[str, Any]:
        return {
            "audience": request.get("audience") or "大众",
            "goal": "做成适合传播、阅读和二次创作的风格化文本",
            "angle": f"从{request['topic']}的事实基础和传播表达切入",
            "outline": [
                {"section": "开头", "purpose": "先建立情绪和主题"},
                {"section": "主体", "purpose": "展开核心事实与重点内容"},
                {"section": "结尾", "purpose": "形成记忆点并方便传播"},
            ],
            "must_keep_facts": request.get("locked_facts", []),
            "emphasis_points": extracted.get("historical_info") or request.get("focus", []),
            "tone": _compose_tone(request),
            "length_hint": MODE_SPECS_BY_VALUE[request["target_mode"]].length_hint,
        }

    @staticmethod
    def _generate(request: dict[str, Any], extracted: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
        topic = request["topic"]
        style_profile = str(request.get("style_profile") or "")
        common = {
            "mode": request["target_mode"],
            "retained_facts": request.get("locked_facts", []),
            "keywords": request.get("keywords", [])[:6],
            "style_note": _compose_style_note(request),
        }
        lead, body, ending = _style_blocks(topic, style_profile, extracted, plan)
        return {
            **common,
            "title": _style_title(topic, style_profile),
            "lead": lead,
            "body": body,
            "ending": ending,
        }

    @staticmethod
    def _validate(request: dict[str, Any], output: dict[str, Any], mode_spec: dict[str, Any]) -> dict[str, Any]:
        combined = " ".join(str(value) for value in output.values())
        facts = request.get("locked_facts", [])
        focus = request.get("focus", [])
        fact_retention = sum(1 for fact in facts if fact in combined)
        focus_coverage = sum(1 for item in focus if item in combined)
        required_fields = mode_spec["required_fields"]
        structure_ok = all(field in output for field in required_fields)
        return {
            "passed": structure_ok and fact_retention >= max(len(facts) - 1, 0),
            "fact_retention": {"hit": fact_retention, "total": len(facts)},
            "focus_coverage": {"hit": focus_coverage, "total": len(focus)},
            "structure_ok": structure_ok,
            "hallucination_risk": "low",
            "notes": [
                "这是本地 demo 校验结果，不等于真实模型评测。",
                "切换到正式模型后，这一层可以继续保留用于兜底检查。",
            ],
        }


MODE_SPECS_BY_VALUE = {spec.mode.value: spec for spec in MODE_SPECS.values()}


def _normalize_keywords(value: Any, fallback: list[str]) -> list[str]:
    if isinstance(value, list):
        cleaned = [str(item).strip() for item in value if str(item).strip()]
        if cleaned:
            return cleaned[:8]
    return fallback[:8]


def _normalize_style_note(value: Any, request: GenerationRequest) -> str:
    text = str(value or "").strip()
    if text:
        return text
    return _compose_style_note(request.to_dict())


def _compose_style_note(request: dict[str, Any]) -> str:
    parts = [f"采用{request.get('style') or '通俗、生动'}风格", f"面向{request.get('audience') or '大众'}"]
    if request.get("style_profile"):
        parts.append(f"风格档案：{request['style_profile']}")
    if request.get("export_platform"):
        parts.append(f"导出平台：{request['export_platform']}")
    return "，".join(parts)


def _compose_tone(request: dict[str, Any]) -> str:
    parts = [request.get("style") or "通俗、生动"]
    if request.get("style_profile"):
        parts.append(request["style_profile"])
    if request.get("edit_instruction"):
        parts.append(f"编辑要求：{request['edit_instruction']}")
    return "；".join(parts)


def _style_title(topic: str, style_profile: str) -> str:
    if style_profile == "种草笔记风":
        return f"原来{topic}这么有感觉！"
    if style_profile == "治愈暖心风":
        return f"把{topic}慢慢讲给你听"
    if style_profile == "幽默段子风":
        return f"{topic}，比你想的更有梗"
    if style_profile == "深夜电台风":
        return f"今晚，我们聊聊{topic}"
    if style_profile == "平行时空风":
        return f"如果你穿进{topic}的那一天"
    if style_profile == "纪录片解说风":
        return f"{topic}：被时间保存下来的记忆"
    if style_profile == "科普百科风":
        return f"{topic}到底是什么"
    if style_profile == "童话冒险风":
        return f"{topic}的奇妙冒险"
    return f"重新认识{topic}"


def _style_blocks(topic: str, style_profile: str, extracted: dict[str, Any], plan: dict[str, Any]) -> tuple[str, list[str], str]:
    facts = '；'.join(extracted.get('core_facts', [])[:2]) or topic
    focus = '、'.join(plan.get('emphasis_points', [])[:2]) or '历史渊源和文化价值'

    if style_profile == "种草笔记风":
        return (
            f"真的很适合分享的一项非遗内容，先别划走！{topic}比想象中更有故事感。",
            [
                f"先记住这几个点：{facts}。",
                f"它最打动人的地方，其实就在{focus}这些细节里。",
                "看完会觉得，这不只是传统资料，更像一段还在发光的生活记忆。",
            ],
            "适合收藏、转发，也适合发给那个总说看不懂非遗的朋友。",
        )
    if style_profile == "治愈暖心风":
        return (
            f"有些内容适合慢慢读，像午后的光落下来一样，{topic}就是这样。",
            [
                f"它先把一些真实的信息轻轻放在你面前：{facts}。",
                f"再往里走一点，会看见{focus}这些更安静也更长久的意义。",
                "它不喧哗，却能让人慢慢记住。",
            ],
            "读到最后，会明白有些传统不是过去式，而是仍在今天悄悄生长。",
        )
    if style_profile == "幽默段子风":
        return (
            f"别误会，{topic}可不是高冷选手，它其实挺会拿捏气氛。",
            [
                f"先上硬核信息：{facts}。",
                f"但真正让人上头的，是它背后那套{focus}的门道。",
                "说白了，它不是老古董摆件，而是很能打的文化前辈。",
            ],
            "笑着看完，反而会更容易把它记住。",
        )
    if style_profile == "深夜电台风":
        return (
            f"夜深一点的时候，再读{topic}，会更容易听见它缓慢而真实的回声。",
            [
                f"先把这些事实放在耳边：{facts}。",
                f"然后你会慢慢理解，为什么{focus}会让它一直留在人的记忆里。",
                "它像一段不急着说完的声音，越安静，越有画面。",
            ],
            "如果今晚你愿意停一停，它也许会在你心里留得更久。",
        )
    if style_profile == "平行时空风":
        return (
            f"如果这一刻你正站在{topic}发生的现场，你会先被它的气息包围。",
            [
                f"你抬眼看见的第一批线索，是这些真实信息：{facts}。",
                f"再往前走，你会一步步进入{focus}这些更深的层次。",
                "你像是在穿过时间，但脚下踩着的，始终是真实存在过的文化痕迹。",
            ],
            "等你回过神来，会发现自己已经和它并肩走过一段路。",
        )
    if style_profile == "纪录片解说风":
        return (
            f"镜头缓慢推进，{topic}在时间之中显现出它真正的轮廓。",
            [
                f"首先需要被看见的，是这些清晰而可靠的事实：{facts}。",
                f"而真正支撑它延续下来的，是{focus}所构成的文化重量。",
                "它既属于具体的人与地域，也属于更长久的共同记忆。",
            ],
            "当讲述重新发生，传统也就以新的方式继续存在。",
        )
    if style_profile == "科普百科风":
        return (
            f"如果想真正看懂{topic}，只知道名字还不够，还要知道它是怎么形成并延续下来的。",
            [
                f"可以先从这些基础事实入手：{facts}。",
                f"再进一步理解它的关键逻辑：{focus}。",
                "这样看，非遗就不只是被观看的对象，而是可以被理解的文化系统。",
            ],
            "知道它是什么，也知道它为什么重要，理解就真正发生了。",
        )
    if style_profile == "童话冒险风":
        return (
            f"在故事开始的时候，{topic}像一位会说话的老朋友，轻轻推开了冒险的大门。",
            [
                f"它先告诉你一些必须记住的秘密：{facts}。",
                f"走着走着，你会发现最珍贵的宝藏，其实是{focus}这些被传下来的东西。",
                "每往前一步，传统都不再遥远，而像一个会发光的伙伴。",
            ],
            "故事结束时，你会想把它讲给更多人听，让冒险继续下去。",
        )
    return (
        f"{topic}不是一条静止的资料，它本身就带着可以继续被讲述的力量。",
        [
            f"先看真实信息：{facts}。",
            f"再看真正值得记住的重点：{focus}。",
            "当表达方式变得更贴近人，它就更容易重新被看见。",
        ],
        "于是，理解和传播也就自然发生了。",
    )
