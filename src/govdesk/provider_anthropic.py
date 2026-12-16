"""Optional Claude provider. Install with ``pip install "mentoria-govdesk[anthropic]"``."""

from __future__ import annotations

import os

from .knowledge import Passage
from .llm import SYSTEM_PROMPT, build_user_prompt

DEFAULT_MODEL = "claude-opus-5-5"
FALLBACK_BETA = "server-side-fallback-2026-07-01"


class AnthropicProvider:
    name = "anthropic"

    def __init__(self, model: str | None = None, client=None):
        if client is None:
            import anthropic

            # Credentials come from the environment (ANTHROPIC_API_KEY or an `ant auth login` profile).
            client = anthropic.Anthropic()
        self._client = client
        self.model = model or os.environ.get("GOVDESK_ANTHROPIC_MODEL", DEFAULT_MODEL)

    def answer(self, question: str, passages: list[Passage]) -> str | None:
        response = self._client.beta.messages.create(
            model=self.model,
            max_tokens=4000,
            # Rephrasing a handful of short articles is routine work.
            output_config={"effort": "low"},
            # If a safety classifier declines the request, let the API retry it on a fallback model.
            betas=[FALLBACK_BETA],
            fallbacks="default",
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_user_prompt(question, passages)}],
        )
        if response.stop_reason != "end_turn":
            # Refused or cut off: the agent falls back to quoting the articles.
            return None
        text = "".join(block.text for block in response.content if block.type == "text").strip()
        return text or None
