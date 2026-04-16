from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from services.model_capability.config import DEFAULT_ENV_PATH, load_env_file


@dataclass(frozen=True, slots=True)
class WebSearchSettings:
    provider: str
    api_key: str
    base_url: str
    timeout: int = 15


@dataclass(frozen=True, slots=True)
class WebSearchResult:
    title: str
    url: str
    snippet: str


def load_web_search_settings() -> WebSearchSettings | None:
    file_values = load_env_file(DEFAULT_ENV_PATH)
    merged = {**file_values, **os.environ}

    provider = str(merged.get("WEB_SEARCH_PROVIDER") or "").strip().lower()
    api_key = str(merged.get("WEB_SEARCH_API_KEY") or "").strip()
    base_url = str(merged.get("WEB_SEARCH_BASE_URL") or "").strip()
    timeout = int(str(merged.get("WEB_SEARCH_TIMEOUT") or 15).strip())

    if not provider or not api_key:
        return None

    if provider == "tavily":
        return WebSearchSettings(
            provider=provider,
            api_key=api_key,
            base_url=base_url or "https://api.tavily.com/search",
            timeout=timeout,
        )

    raise RuntimeError(f"Unsupported web search provider: {provider}")


class TavilySearchClient:
    def __init__(self, settings: WebSearchSettings):
        self.settings = settings

    def search(self, *, query: str, max_results: int) -> list[WebSearchResult]:
        payload = self._request_search(query=query, max_results=max_results)
        return self._extract_results(payload)

    def _request_search(self, *, query: str, max_results: int) -> dict[str, Any]:
        body = {
            "api_key": self.settings.api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": max_results,
            "include_answer": False,
            "include_raw_content": False,
        }
        request = Request(
            self.settings.base_url,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.settings.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(
                f"Web search request failed with HTTP {exc.code}: {detail}"
            ) from exc
        except URLError as exc:
            raise RuntimeError(f"Web search request failed: {exc}") from exc

    @staticmethod
    def _extract_results(payload: dict[str, Any]) -> list[WebSearchResult]:
        results = payload.get("results") or []
        normalized: list[WebSearchResult] = []
        for item in results:
            title = str(item.get("title") or "").strip()
            url = str(item.get("url") or "").strip()
            snippet = str(item.get("content") or "").strip()
            if not title or not url:
                continue
            normalized.append(
                WebSearchResult(title=title, url=url, snippet=snippet)
            )
        return normalized
