from __future__ import annotations

import importlib
import importlib.util
import inspect
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from .schemas import GenerationRequest


DEFAULT_LOCAL_MODEL_PATH = Path(__file__).resolve().parents[2] / "constrained_decode.py"
DEFAULT_MODULE_NAME = "constrained_decode"
DEFAULT_FUNCTION_CANDIDATES = (
    "generate_text",
    "generate",
    "run",
    "decode",
    "constrained_decode",
)


@dataclass(frozen=True, slots=True)
class LocalModelTextGenerator:
    source: str
    function: Callable[..., Any]

    def generate(self, request: GenerationRequest, generation_prompt: str) -> str:
        kwargs = {
            "text": request.source_text,
            "source_text": request.source_text,
            "style": request.style,
            "style_profile": request.style_profile,
            "style_instruction": request.style_instruction,
            "prompt": generation_prompt,
            "instruction": request.instruction,
            "edit_instruction": request.edit_instruction,
            "mode": request.target_mode.value,
            "topic": request.topic,
            "title": request.source_title,
            "keywords": request.keywords,
            "audience": request.audience,
            "export_platform": request.export_platform,
            "max_chars": request.max_chars,
        }
        result = _invoke_flexibly(self.function, kwargs)
        if isinstance(result, dict):
            for key in ("text", "content", "generated_text", "output"):
                value = result.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
            return str(result)
        if isinstance(result, list):
            return "\n".join(str(item).strip() for item in result if str(item).strip())
        return str(result).strip()


def load_local_generator() -> LocalModelTextGenerator | None:
    function_name = str(os.getenv("FY_LOCAL_MODEL_FUNCTION") or "").strip()
    path_from_env = str(os.getenv("FY_LOCAL_MODEL_PATH") or "").strip()
    module_name = str(os.getenv("FY_LOCAL_MODEL_MODULE") or DEFAULT_MODULE_NAME).strip()

    module = None
    source = ""

    if path_from_env:
        module = _load_module_from_path(Path(path_from_env))
        source = path_from_env
    elif DEFAULT_LOCAL_MODEL_PATH.exists():
        module = _load_module_from_path(DEFAULT_LOCAL_MODEL_PATH)
        source = str(DEFAULT_LOCAL_MODEL_PATH)
    else:
        try:
            module = importlib.import_module(module_name)
            source = module_name
        except ModuleNotFoundError:
            return None

    function = _resolve_function(module, function_name)
    if function is None:
        raise RuntimeError(
            f"Local model module '{source}' loaded but no usable generation function was found."
        )
    return LocalModelTextGenerator(source=source, function=function)


def build_local_generation_prompt(request: GenerationRequest) -> str:
    lines = [
        "任务：基于给定文本做风格化内容重构",
        f"主题：{request.topic}",
        f"基础风格：{request.style}",
        f"风格档案：{request.style_profile or '无'}",
        f"风格补充：{request.style_instruction or '无'}",
        f"受众：{request.audience}",
        f"补充要求：{request.instruction or '无'}",
        f"编辑要求：{request.edit_instruction or '无'}",
        f"导出平台：{request.export_platform or '未指定'}",
    ]
    if request.max_chars:
        lines.append(f"字数限制：尽量不超过{request.max_chars}字")
    if request.keywords:
        lines.append(f"关键词：{'、'.join(request.keywords[:6])}")
    if request.locked_facts:
        lines.append(f"必须保留的事实：{'；'.join(request.locked_facts[:6])}")
    if request.focus:
        lines.append(f"重点内容：{'、'.join(request.focus[:6])}")
    lines.append("原始文本：")
    lines.append(request.source_text)
    return "\n".join(lines)


def _load_module_from_path(path: Path):
    if not path.exists():
        raise RuntimeError(f"Local model file not found: {path}")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load local model module from: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _resolve_function(module: Any, function_name: str) -> Callable[..., Any] | None:
    names = [function_name] if function_name else []
    names.extend(name for name in DEFAULT_FUNCTION_CANDIDATES if name not in names)
    for name in names:
        if not name:
            continue
        function = getattr(module, name, None)
        if callable(function):
            return function
    return None


def _invoke_flexibly(function: Callable[..., Any], kwargs: dict[str, Any]) -> Any:
    signature = inspect.signature(function)
    params = signature.parameters
    if any(param.kind == inspect.Parameter.VAR_KEYWORD for param in params.values()):
        return function(**kwargs)

    accepted_kwargs = {name: value for name, value in kwargs.items() if name in params}
    if accepted_kwargs:
        return function(**accepted_kwargs)

    positional_values = []
    for candidate in ("text", "style", "instruction"):
        if candidate in kwargs:
            positional_values.append(kwargs[candidate])
        if len(positional_values) >= len(params):
            break
    return function(*positional_values[: len(params)])
