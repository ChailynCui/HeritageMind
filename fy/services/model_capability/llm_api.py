from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .config import LLMSettings
from .prompts import StepCall
from .workflow import LLMClient


@dataclass(slots=True)
class OpenAICompatibleLLMClient(LLMClient):
    settings: LLMSettings
    message_history: list[dict[str, str]] = field(default_factory=list)

    def complete_json(self, call: StepCall) -> dict[str, Any]:
        payload = self._request_chat_completion(self._build_messages(call))
        content = self._extract_content(payload)
        result = self._parse_json_content(content)
        self._remember(call, content)
        return result

    def complete_text(self, *, system_prompt: str, user_prompt: str) -> str:
        payload = self._request_chat_completion(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
        )
        return self._extract_content(payload)

    def _build_messages(self, call: StepCall) -> list[dict[str, str]]:
        history = self.message_history[-self.settings.max_history :]
        return [
            {"role": "system", "content": call.system_prompt},
            *history,
            {"role": "user", "content": call.user_prompt},
        ]

    def _request_chat_completion(self, messages: list[dict[str, str]]) -> dict[str, Any]:
        body = {
            "model": self.settings.model,
            "temperature": self.settings.temperature,
            "messages": messages,
        }
        request = Request(
            self.settings.chat_completions_url,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.settings.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.settings.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"LLM request failed with HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise RuntimeError(f"LLM request failed: {exc}") from exc

    @staticmethod
    def _extract_content(payload: dict[str, Any]) -> str:
        choices = payload.get("choices") or []
        if not choices:
            raise RuntimeError(f"LLM response missing choices: {payload}")
        message = choices[0].get("message") or {}
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError(f"LLM response missing content: {payload}")
        return content.strip()

    @staticmethod
    def _parse_json_content(content: str) -> dict[str, Any]:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = _strip_code_fence(cleaned)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start == -1 or end == -1 or end <= start:
                raise RuntimeError(f"LLM did not return valid JSON: {content}")
            snippet = cleaned[start : end + 1]
            try:
                return json.loads(snippet)
            except json.JSONDecodeError as exc:
                raise RuntimeError(f"LLM did not return valid JSON: {content}") from exc

    def _remember(self, call: StepCall, assistant_content: str) -> None:
        self.message_history.extend(
            [
                {"role": "user", "content": call.user_prompt},
                {"role": "assistant", "content": assistant_content},
            ]
        )
        max_messages = max(self.settings.max_history * 2, 2)
        if len(self.message_history) > max_messages:
            self.message_history = self.message_history[-max_messages:]


def _strip_code_fence(content: str) -> str:
    lines = content.splitlines()
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].startswith("```"):
        return "\n".join(lines[1:-1]).strip()
    return content
