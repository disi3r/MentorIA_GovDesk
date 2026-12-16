"""Retrieval and abstention evaluation against a golden question set."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .agent import MIN_COVERAGE
from .knowledge import KnowledgeBase


@dataclass
class EvalReport:
    answerable: int
    hit_at_1: int
    hit_at_3: int
    wrongly_abstained: int
    unanswerable: int
    correctly_abstained: int
    failures: list[str]

    def summary(self) -> str:
        lines = [
            f"Answerable questions:   {self.answerable}",
            f"  expected article is the top result:   {self.hit_at_1}/{self.answerable}",
            f"  expected article is in the answer set: {self.hit_at_3}/{self.answerable}",
            f"  wrongly abstained:                     {self.wrongly_abstained}/{self.answerable}",
            f"Out-of-scope questions: {self.unanswerable}",
            f"  correctly abstained:                   {self.correctly_abstained}/{self.unanswerable}",
        ]
        lines += [f"  FAIL {f}" for f in self.failures]
        return "\n".join(lines)


def evaluate(knowledge: KnowledgeBase, golden_path: Path, min_coverage: float = MIN_COVERAGE) -> EvalReport:
    cases = json.loads(golden_path.read_text(encoding="utf-8"))["cases"]
    report = EvalReport(0, 0, 0, 0, 0, 0, [])
    for case in cases:
        hits = knowledge.search(case["q"])
        abstains = not hits or hits[0].coverage < min_coverage
        citations = [h.passage.citation for h in hits]
        if case["expect"] is None:
            report.unanswerable += 1
            if abstains:
                report.correctly_abstained += 1
            else:
                report.failures.append(f"should abstain: {case['q']} -> {citations[0]}")
            continue
        report.answerable += 1
        if abstains:
            report.wrongly_abstained += 1
            report.failures.append(f"abstained: {case['q']} (wanted {case['expect']})")
            continue
        report.hit_at_1 += citations[0] == case["expect"]
        if case["expect"] in citations:
            report.hit_at_3 += 1
        else:
            report.failures.append(f"missed: {case['q']} -> {citations} (wanted {case['expect']})")
    return report
