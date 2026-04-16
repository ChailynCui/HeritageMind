from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"


@dataclass(frozen=True, slots=True)
class LLMSettings:
    api_key: str
    base_url: str
    model: str
    timeout: int = 30
    max_history: int = 12
    temperature: float = 0.2

    @property
    def chat_completions_url(self) -> str:
        return self.base_url.rstrip("/") + "/chat/completions"


def load_env_file(path: str | Path = DEFAULT_ENV_PATH) -> dict[str, str]:
    file_path = Path(path)
    values: dict[str, str] = {}
    if not file_path.exists():
        return values

    for raw_line in file_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def load_llm_settings(env_path: str | Path = DEFAULT_ENV_PATH) -> LLMSettings | None:
    file_values = load_env_file(env_path)
    merged = {**file_values, **os.environ}

    api_key = str(merged.get("LLM_API_KEY") or "").strip()
    base_url = str(merged.get("LLM_BASE_URL") or "").strip()
    model = str(merged.get("LLM_MODEL") or "").strip()

    if not api_key or not base_url or not model:
        return None

    timeout = int(str(merged.get("LLM_TIMEOUT") or 30).strip())
    max_history = int(str(merged.get("LLM_MAX_HISTORY") or 12).strip())
    temperature = float(str(merged.get("LLM_TEMPERATURE") or 0.2).strip())

    return LLMSettings(
        api_key=api_key,
        base_url=base_url,
        model=model,
        timeout=timeout,
        max_history=max_history,
        temperature=temperature,
    )
