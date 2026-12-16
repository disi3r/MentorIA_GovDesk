"""Answer providers.

A provider turns a question plus retrieved regulation articles into an answer.
The default, ``ExtractiveProvider``, quotes the articles verbatim: it needs no
network, no API key and cannot invent content. Generative providers are
optional and their output is only shown if it passes ``citations_are_valid``.
"""

from __future__ import annotations

import os
import re
from typing import Protocol

from .knowledge import Passage

SYSTEM_PROMPT = """\
Eres el asistente de orientación de un ayuntamiento. Respondes preguntas de \
vecinos sobre trámites municipales usando únicamente los artículos numerados \
que recibes junto a la pregunta.

Los vecinos confían en lo que dices para decidir qué hacer, y un dato \
inventado (un plazo, una tasa, un requisito) puede hacerles perder un derecho \
o dinero. Por eso:
- Usa solo lo que dicen los artículos. Si no alcanzan para responder, dilo y \
no completes con conocimiento general.
- Después de cada afirmación indica el artículo que la respalda con su número \
entre corchetes, por ejemplo [1].
- Escribe en español claro, en frases cortas, sin jerga legal. Explica qué \
debe hacer la persona, cuánto cuesta y cuánto tarda cuando los artículos lo digan.
- No des asesoría legal sobre casos particulares ni opines sobre la norma.
"""

CITATION_MARKER = re.compile(r"\[(\d+)\]")


class AnswerProvider(Protocol):
    name: str

    def answer(self, question: str, passages: list[Passage]) -> str | None:
        """Return an answer citing passages as [1], [2]... or None if unable."""


def format_passages(passages: list[Passage]) -> str:
    return "\n\n".join(f"[{i}] {p.citation} ({p.heading}): {p.text}" for i, p in enumerate(passages, start=1))


def build_user_prompt(question: str, passages: list[Passage]) -> str:
    return f"Artículos:\n\n{format_passages(passages)}\n\nPregunta del vecino: {question}"


def citations_are_valid(answer: str, passage_count: int) -> bool:
    """True if the answer cites at least one passage and only passages that exist."""
    cited = [int(n) for n in CITATION_MARKER.findall(answer)]
    return bool(cited) and all(1 <= n <= passage_count for n in cited)


class ExtractiveProvider:
    """Quotes the best-matching articles verbatim."""

    name = "extractive"

    def answer(self, question: str, passages: list[Passage]) -> str | None:
        if not passages:
            return None
        return "\n\n".join(
            f"Según {p.citation} ({p.heading}): {p.text} [{i}]" for i, p in enumerate(passages[:2], start=1)
        )


def provider_from_env() -> AnswerProvider:
    """Select a provider with GOVDESK_PROVIDER (extractive | anthropic | openai-compatible)."""
    choice = os.environ.get("GOVDESK_PROVIDER", "extractive").strip().lower()
    if choice == "extractive":
        return ExtractiveProvider()
    if choice == "anthropic":
        from .provider_anthropic import AnthropicProvider

        return AnthropicProvider()
    if choice in {"openai-compatible", "openai"}:
        from .provider_openai_compatible import OpenAICompatibleProvider

        return OpenAICompatibleProvider()
    raise ValueError(f"Unknown GOVDESK_PROVIDER {choice!r}")
