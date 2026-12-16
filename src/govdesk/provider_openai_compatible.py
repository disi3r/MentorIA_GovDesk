"""Optional provider for any server exposing an OpenAI-style ``/chat/completions`` endpoint.

This covers hosted APIs and self-hosted open-weight models (Ollama, vLLM,
llama.cpp server...), which is what a municipality with strict data-residency
rules will usually need. Uses only the standard library.

Environment:
    GOVDESK_OPENAI_BASE_URL  e.g. https://api.openai.com/v1 or http://localhost:11434/v1
    GOVDESK_OPENAI_MODEL     required; there is no default model
    GOVDESK_OPENAI_API_KEY   optional for local servers
"""

from __future__ import annotations

import json
import os
import urllib.request

from .knowledge import Passage
from .llm import SYSTEM_PROMPT, build_user_prompt


class OpenAICompatibleProvider:
    name = "openai-compatible"

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        api_key: str | None = None,
        timeout: float = 60.0,
    ):
        self.base_url = (base_url or os.environ.get("GOVDESK_OPENAI_BASE_URL", "")).rstrip("/")
        self.model = model or os.environ.get("GOVDESK_OPENAI_MODEL", "")
        self._api_key = api_key or os.environ.get("GOVDESK_OPENAI_API_KEY", "")
        self._timeout = timeout
        if not self.base_url.startswith(("http://", "https://")) or not self.model:
            raise ValueError("Set GOVDESK_OPENAI_BASE_URL (http/https) and GOVDESK_OPENAI_MODEL")

    def _post(self, payload: dict) -> dict:
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        request = urllib.request.Request(  # noqa: S310 - scheme checked in __init__
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
        )
        with urllib.request.urlopen(request, timeout=self._timeout) as response:  # noqa: S310
            return json.load(response)

    def answer(self, question: str, passages: list[Passage]) -> str | None:
        body = self._post(
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": build_user_prompt(question, passages)},
                ],
            }
        )
        choices = body.get("choices") or []
        if not choices or choices[0].get("finish_reason") not in (None, "stop"):
            return None
        return (choices[0].get("message", {}).get("content") or "").strip() or None
