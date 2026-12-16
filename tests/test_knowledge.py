from pathlib import Path

import pytest

from govdesk.agent import MIN_COVERAGE, SAMPLE_DATA
from govdesk.evaluation import evaluate
from govdesk.knowledge import KnowledgeBase, parse_document

GOLDEN = Path(__file__).parent.parent / "evals" / "golden.json"


def test_parse_document_splits_by_article():
    raw = (
        "---\nid: ORD-9\ntitle: Prueba\n---\n\n## Artículo 1. Objeto\n\nUno.\n\n## Artículo 2. Plazo\n\nDos\nlíneas.\n"
    )
    first, second = parse_document(raw, "fallback")
    assert first.citation == "ORD-9, Art. 1"
    assert first.heading == "Objeto"
    assert second.text == "Dos líneas."


def test_empty_corpus_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        KnowledgeBase.from_directory(tmp_path)


def test_synonyms_bridge_citizen_and_legal_vocabulary():
    passages = parse_document(
        "## Artículo 1. Tasa\n\nLa tasa es de 100 pesos.\n\n## Artículo 2. Horario\n\nAbre a las ocho.\n", "D"
    )
    assert not KnowledgeBase(passages).search("¿Cuánto cuesta?")
    hits = KnowledgeBase(passages, {"costo": ["cuesta", "tasa"]}).search("¿Cuánto cuesta?")
    assert hits[0].passage.article == "1"
    assert hits[0].coverage == 1.0


def test_golden_set_thresholds():
    knowledge = KnowledgeBase.from_directory(SAMPLE_DATA / "normativa", SAMPLE_DATA / "synonyms.json")
    report = evaluate(knowledge, GOLDEN, MIN_COVERAGE)
    # Abstaining when there is no legal basis matters most: never regress it.
    assert report.correctly_abstained == report.unanswerable
    assert report.wrongly_abstained == 0
    assert report.hit_at_3 / report.answerable >= 0.9
    assert report.hit_at_1 / report.answerable >= 0.85
