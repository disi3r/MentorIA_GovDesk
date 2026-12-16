"""Knowledge base: municipal regulations split by article and ranked with BM25.

Each regulation is one Markdown file with a small front-matter block and one
``## Artículo N. Título`` heading per article. An article is the unit of
retrieval and the unit of citation, so every answer can point at the exact
provision it came from.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from .text import normalize, stem, tokenize

_HEADING = re.compile(r"^##\s+(.*)$", re.MULTILINE)
_ARTICLE = re.compile(r"art[ií]culo\s+(\d+)\.?\s*(.*)", re.IGNORECASE)


@dataclass(frozen=True)
class Passage:
    doc_id: str
    doc_title: str
    article: str
    heading: str
    text: str

    @property
    def citation(self) -> str:
        return f"{self.doc_id}, Art. {self.article}" if self.article else self.doc_id

    def as_dict(self) -> dict[str, str]:
        return {
            "citation": self.citation,
            "document": self.doc_title,
            "heading": self.heading,
            "text": self.text,
        }


@dataclass(frozen=True)
class Hit:
    passage: Passage
    score: float
    coverage: float
    """IDF-weighted share of the question's terms found in the passage (0-1)."""


def parse_document(raw: str, fallback_id: str) -> list[Passage]:
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        _, front, body = raw.split("---", 2)
        for line in front.strip().splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    doc_id = meta.get("id", fallback_id)
    title = meta.get("title", doc_id)

    passages = []
    matches = list(_HEADING.finditer(body))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        text = " ".join(body[match.end() : end].split())
        if not text:
            continue
        heading = match.group(1).strip()
        article = _ARTICLE.match(heading)
        passages.append(
            Passage(
                doc_id=doc_id,
                doc_title=title,
                article=article.group(1) if article else "",
                heading=(article.group(2).strip() if article else heading) or heading,
                text=text,
            )
        )
    return passages


def load_corpus(directory: Path) -> list[Passage]:
    passages: list[Passage] = []
    for path in sorted(directory.glob("*.md")):
        passages.extend(parse_document(path.read_text(encoding="utf-8"), path.stem))
    if not passages:
        raise ValueError(f"No regulation articles found in {directory}")
    return passages


class KnowledgeBase:
    """BM25 index over regulation articles."""

    def __init__(
        self,
        passages: list[Passage],
        synonyms: dict[str, list[str]] | None = None,
        k1: float = 1.5,
        b: float = 0.75,
    ):
        self.passages = passages
        # Citizens say "cuánto cuesta"; ordinances say "tasa". Each group of
        # synonyms is collapsed to one canonical term at index and query time.
        self._canonical = {
            stem(normalize(word)): stem(normalize(canonical))
            for canonical, group in (synonyms or {}).items()
            for word in [canonical, *group]
        }
        self._k1 = k1
        self._b = b
        # The heading is indexed twice: article titles are short, precise summaries.
        self._terms = [Counter(self._terms_of(f"{p.heading} {p.heading} {p.text}")) for p in passages]
        self._lengths = [sum(c.values()) for c in self._terms]
        self._avg_length = sum(self._lengths) / len(self._lengths)
        document_frequency: Counter[str] = Counter()
        for counts in self._terms:
            document_frequency.update(counts.keys())
        n = len(passages)
        self._idf = {term: math.log(1 + (n - df + 0.5) / (df + 0.5)) for term, df in document_frequency.items()}
        self._unseen_idf = math.log(1 + (n + 0.5) / 0.5)

    @classmethod
    def from_directory(cls, directory: Path, synonyms_path: Path | None = None) -> KnowledgeBase:
        synonyms = None
        if synonyms_path and synonyms_path.exists():
            synonyms = json.loads(synonyms_path.read_text(encoding="utf-8"))
        return cls(load_corpus(directory), synonyms)

    def _terms_of(self, text: str) -> list[str]:
        return [self._canonical.get(term, term) for term in tokenize(text)]

    def search(self, question: str, limit: int = 3) -> list[Hit]:
        query = list(dict.fromkeys(self._terms_of(question)))
        if not query:
            return []
        total_weight = sum(self._idf.get(t, self._unseen_idf) for t in query)
        hits = []
        for passage, counts, length in zip(self.passages, self._terms, self._lengths, strict=True):
            score = 0.0
            matched_weight = 0.0
            for term in query:
                tf = counts.get(term, 0)
                if not tf:
                    continue
                idf = self._idf[term]
                norm = tf + self._k1 * (1 - self._b + self._b * length / self._avg_length)
                score += idf * tf * (self._k1 + 1) / norm
                matched_weight += idf
            if score > 0:
                hits.append(Hit(passage, score, matched_weight / total_weight))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:limit]
