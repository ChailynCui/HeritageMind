from __future__ import annotations

from typing import Any


def render_output(output: dict[str, Any]) -> str:
    return _join_blocks(
        output.get("title"),
        output.get("lead"),
        _render_list(output.get("body")),
        output.get("ending"),
    )


def _render_list(value: Any, prefix: str = "") -> str:
    if isinstance(value, list):
        lines = []
        for item in value:
            text = _flatten(item)
            if text:
                lines.append(f"{prefix}{text}" if prefix else text)
        return "\n".join(lines)
    return _flatten(value)


def _join_blocks(*parts: Any) -> str:
    blocks = [_flatten(part) for part in parts]
    return "\n\n".join(block for block in blocks if block)


def _flatten(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return "\n".join(item for item in (_flatten(item) for item in value) if item)
    if isinstance(value, dict):
        return "\n".join(item for item in (_flatten(item) for item in value.values()) if item)
    return str(value).strip()
