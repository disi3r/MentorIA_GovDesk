"""Rule-based intent classification.

Rules, not a model, decide what the agent *does*: starting a procedure,
looking up a case or handing off to a person must be predictable and
explainable to an auditor. A language model is only ever used to phrase
answers (see ``llm.py``).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .procedures import Procedure
from .text import normalize, stem, words

INFO, START, STATUS, HANDOFF, GREETING = "info", "start", "status", "handoff", "greeting"

_HANDOFF = re.compile(r"\b(humano|persona|funcionari[oa]|operador(a)?|agente|emplead[oa])\b")
_STATUS = re.compile(r"\b(estado|estatus|seguimiento|como va|expediente|numero de caso)\b")
_ACTION = re.compile(
    r"\b(quiero|quisiera|necesito|deseo|vengo a|voy a|para|me gustaria)\s+"
    r"(solicitar|pedir|iniciar|empezar|hacer|tramitar|reportar|registrar|inscribir|presentar|abrir|que)\b"
)
_QUESTION_OPENERS = (
    "como", "cuanto", "cuanta", "cuantos", "cuantas", "que", "cual", "cuales", "donde",
    "cuando", "quien", "puedo", "puede", "se puede", "hay", "es ", "tengo que", "debo",
)  # fmt: skip
_GREETING = {"hola", "buenas", "buenos dias", "buenas tardes", "buenas noches", "saludos", "ayuda", "menu"}
AFFIRMATIVE = {"si", "iniciar", "claro", "ok", "dale", "correcto", "confirmo", "confirmar", "de acuerdo"}
NEGATIVE = {"no", "cancelar", "salir", "ninguno", "nada"}


@dataclass(frozen=True)
class Intent:
    kind: str
    procedure_id: str | None = None
    ticket_id: str | None = None


def is_affirmative(message: str) -> bool:
    return normalize(message).strip(" .!¡") in AFFIRMATIVE


def is_negative(message: str) -> bool:
    return normalize(message).strip(" .!¡") in NEGATIVE


def match_procedure(message: str, procedures: dict[str, Procedure]) -> str | None:
    """The procedure sharing most keywords with the message, if it is unambiguous."""
    stems = {stem(w) for w in words(message)}
    scores = sorted(((len(stems & p.keywords), p.id) for p in procedures.values()), reverse=True)
    if not scores or scores[0][0] == 0:
        return None
    if len(scores) > 1 and scores[0][0] == scores[1][0]:
        return None
    return scores[0][1]


def classify(message: str, procedures: dict[str, Procedure], ticket_prefix: str) -> Intent:
    text = normalize(message).strip()
    bare = text.strip(" .!¡?¿")

    ticket = re.search(rf"\b{re.escape(ticket_prefix.lower())}-\d{{4}}-\d{{6}}\b", text)
    if ticket:
        return Intent(STATUS, ticket_id=ticket.group(0).upper())
    if bare in _GREETING:
        return Intent(GREETING)
    if _HANDOFF.search(text) and re.search(r"\b(hablar|atienda|comunicar|contactar|pasame|quiero)\b", text):
        return Intent(HANDOFF)

    is_question = "?" in message or bare.startswith(_QUESTION_OPENERS)
    if _STATUS.search(text) and not is_question:
        return Intent(STATUS)
    if not is_question and _ACTION.search(text):
        procedure_id = match_procedure(message, procedures)
        if procedure_id:
            return Intent(START, procedure_id=procedure_id)
    return Intent(INFO)
