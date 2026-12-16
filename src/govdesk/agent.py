"""The GovDesk agent: one deterministic state machine per citizen session.

Design rules enforced here (and covered by tests):

* It answers only from retrieved regulation articles and always cites them.
  When retrieval is weak it abstains and points to a human channel.
* It files a request only after the citizen has seen a summary and confirmed.
* Everything it files starts as "pending human review".
* Every step is written to the audit log with personal data redacted.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import intent as intents
from .audit import AuditLog
from .backends import LocalTicketing, TicketingBackend
from .knowledge import Hit, KnowledgeBase
from .llm import CITATION_MARKER, AnswerProvider, ExtractiveProvider, citations_are_valid
from .privacy import redact
from .procedures import Procedure, ValidationError, load_procedures, validate

SAMPLE_DATA = Path(__file__).parent / "sample_data" / "villa_ejemplo"

# Minimum IDF-weighted share of the question's terms that the best article must
# contain. Below it the agent abstains. Tuned on evals/golden.json.
MIN_COVERAGE = 0.4
MAX_FIELD_ATTEMPTS = 3

DISCLAIMER = "Soy un asistente automático: esta orientación no sustituye el texto de la norma citada."


@dataclass
class Session:
    id: str
    procedure: Procedure | None = None
    collected: dict[str, str] = field(default_factory=dict)
    attempts: int = 0
    awaiting_confirmation: bool = False
    offered: str | None = None

    @property
    def state(self) -> str:
        if self.procedure is None:
            return "idle"
        return "confirming" if self.awaiting_confirmation else "collecting"


@dataclass
class Reply:
    text: str
    intent: str
    state: str
    citations: list[dict[str, str]] = field(default_factory=list)
    ticket_id: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "intent": self.intent,
            "state": self.state,
            "citations": self.citations,
            "ticket_id": self.ticket_id,
        }


class GovDeskAgent:
    def __init__(
        self,
        knowledge: KnowledgeBase,
        procedures: dict[str, Procedure],
        municipality: dict[str, Any],
        ticketing: TicketingBackend,
        audit: AuditLog | None = None,
        provider: AnswerProvider | None = None,
    ):
        self.knowledge = knowledge
        self.procedures = procedures
        self.municipality = municipality
        self.ticketing = ticketing
        self.audit = audit or AuditLog()
        self.provider = provider or ExtractiveProvider()
        self._fallback = ExtractiveProvider()
        self._sessions: dict[str, Session] = {}

    @classmethod
    def from_directory(
        cls,
        data_dir: Path = SAMPLE_DATA,
        audit_path: Path | None = None,
        tickets_path: Path | None = None,
        provider: AnswerProvider | None = None,
    ) -> GovDeskAgent:
        municipality = json.loads((data_dir / "municipality.json").read_text(encoding="utf-8"))
        return cls(
            knowledge=KnowledgeBase.from_directory(data_dir / "normativa", data_dir / "synonyms.json"),
            procedures=load_procedures(data_dir / "procedures.json"),
            municipality=municipality,
            ticketing=LocalTicketing(municipality["ticket_prefix"], tickets_path),
            audit=AuditLog(audit_path),
            provider=provider,
        )

    # -- public API ---------------------------------------------------------

    def new_session_id(self) -> str:
        return uuid.uuid4().hex

    def handle(self, session_id: str, message: str) -> Reply:
        session = self._sessions.setdefault(session_id, Session(session_id))
        message = message.strip()
        # Answers to fields marked as personal (names, IDs, contacts) are never logged, not even redacted.
        personal = session.state == "collecting" and self._current_field(session).pii
        logged = "[protegido]" if personal else redact(message)
        self.audit.record(session.id, "message", text=logged, state=session.state)
        if not message:
            return self._reply(session, intents.GREETING, self._welcome())
        if session.procedure:
            return self._continue_procedure(session, message)

        if session.offered and intents.is_affirmative(message):
            return self._start(session, self.procedures[session.offered])
        session.offered = None

        intent = intents.classify(message, self.procedures, self.municipality["ticket_prefix"])
        self.audit.record(session.id, "intent", intent=intent.kind, procedure=intent.procedure_id)
        if intent.kind == intents.GREETING:
            return self._reply(session, intent.kind, self._welcome())
        if intent.kind == intents.HANDOFF:
            return self._reply(session, intent.kind, self._handoff_text())
        if intent.kind == intents.STATUS:
            return self._status(session, intent.ticket_id)
        if intent.kind == intents.START and intent.procedure_id:
            return self._start(session, self.procedures[intent.procedure_id])
        return self._answer(session, message)

    # -- information --------------------------------------------------------

    def _answer(self, session: Session, question: str) -> Reply:
        hits = self.knowledge.search(question)
        if not hits or hits[0].coverage < MIN_COVERAGE:
            self.audit.record(
                session.id,
                "abstained",
                best=hits[0].passage.citation if hits else None,
                coverage=round(hits[0].coverage, 3) if hits else 0.0,
            )
            return self._reply(
                session,
                intents.INFO,
                "No encontré una norma municipal que responda esa pregunta, y prefiero no "
                f"improvisar. Puede consultarla en {self.municipality['human_channel']}.",
            )

        passages = self._select(hits)
        provider = self.provider.name
        text = None
        try:
            text = self.provider.answer(question, passages)
        except Exception as error:  # noqa: BLE001 - any provider failure falls back to quoting
            self.audit.record(session.id, "provider_error", provider=provider, error=type(error).__name__)
        if not text or not citations_are_valid(text, len(passages)):
            if text:
                self.audit.record(session.id, "ungrounded_answer_discarded", provider=provider)
            provider = self._fallback.name
            text = self._fallback.answer(question, passages) or ""

        # List only the articles the answer actually cites, keeping their numbers.
        cited = sorted({int(n) for n in CITATION_MARKER.findall(text)})
        sources = "\n".join(f"[{n}] {passages[n - 1].citation} — {passages[n - 1].doc_title}" for n in cited)
        text = f"{text}\n\nFuentes:\n{sources}\n\n{DISCLAIMER}"

        related = next((p for p in self.procedures.values() if p.legal_basis == passages[0].doc_id), None)
        if related:
            session.offered = related.id
            text += f"\n\n¿Desea iniciar ahora el trámite «{related.name}»? Responda «sí» para comenzar."

        self.audit.record(
            session.id,
            "answer",
            provider=provider,
            citations=[passages[n - 1].citation for n in cited],
            coverage=round(hits[0].coverage, 3),
        )
        return self._reply(session, intents.INFO, text, citations=[passages[n - 1].as_dict() for n in cited])

    @staticmethod
    def _select(hits: list[Hit]):
        """Keep the best article plus any other that scores close to it."""
        best = hits[0].score
        return [h.passage for h in hits if h.score >= 0.6 * best]

    # -- procedures ---------------------------------------------------------

    def _start(self, session: Session, procedure: Procedure) -> Reply:
        session.procedure = procedure
        session.collected = {}
        session.attempts = 0
        session.awaiting_confirmation = False
        session.offered = None
        self.audit.record(session.id, "procedure_started", procedure=procedure.id)
        intro = (
            f"Vamos a preparar su «{procedure.name}» (base legal: {procedure.legal_basis}). "
            f"Le haré {len(procedure.fields)} preguntas. Puede escribir «cancelar» en cualquier momento.\n\n"
        )
        return self._reply(session, intents.START, intro + self._prompt(session))

    def _current_field(self, session: Session):
        assert session.procedure is not None
        return session.procedure.fields[len(session.collected)]

    def _prompt(self, session: Session) -> str:
        spec = self._current_field(session)
        assert session.procedure is not None
        self.audit.record(session.id, "field_prompted", procedure=session.procedure.id, field=spec.name)
        if spec.choices:
            options = "\n".join(f"  {i}. {c}" for i, c in enumerate(spec.choices, 1))
            return f"{spec.prompt}\n{options}"
        return spec.prompt

    def _continue_procedure(self, session: Session, message: str) -> Reply:
        procedure = session.procedure
        assert procedure is not None

        if intents.normalize(message).strip(" .!") in {"cancelar", "salir"}:
            return self._cancel(session, "cancelled_by_citizen")

        if session.awaiting_confirmation:
            if intents.is_affirmative(message):
                return self._submit(session)
            if intents.is_negative(message):
                return self._cancel(session, "rejected_at_confirmation")
            return self._reply(
                session, intents.START, "Responda «sí» para enviar la solicitud o «no» para descartarla."
            )

        spec = self._current_field(session)
        try:
            value = validate(spec, message)
        except ValidationError as error:
            session.attempts += 1
            self.audit.record(
                session.id, "field_rejected", procedure=procedure.id, field=spec.name, attempt=session.attempts
            )
            if session.attempts >= MAX_FIELD_ATTEMPTS:
                reply = self._cancel(session, "too_many_invalid_answers")
                reply.text = (
                    "No logré registrar ese dato y no quiero hacerle perder tiempo. "
                    f"Puede completar el trámite en {self.municipality['human_channel']}."
                )
                return reply
            return self._reply(session, intents.START, f"{error} {spec.prompt}")

        session.collected[spec.name] = value
        session.attempts = 0
        self.audit.record(session.id, "field_accepted", procedure=procedure.id, field=spec.name)
        if len(session.collected) < len(procedure.fields):
            return self._reply(session, intents.START, self._prompt(session))

        session.awaiting_confirmation = True
        summary = "\n".join(f"  • {name}: {value}" for name, value in session.collected.items())
        return self._reply(
            session,
            intents.START,
            f"Esto es lo que voy a enviar a {procedure.department}:\n{summary}\n\n"
            "¿Es correcto? Responda «sí» para enviar o «no» para descartar.",
        )

    def _submit(self, session: Session) -> Reply:
        procedure = session.procedure
        assert procedure is not None
        ticket = self.ticketing.create(procedure, session.collected)
        pii = {f.name for f in procedure.fields if f.pii}
        self.audit.record(
            session.id,
            "ticket_created",
            procedure=procedure.id,
            ticket=ticket.id,
            status=ticket.status,
            data={k: ("[protegido]" if k in pii else redact(v)) for k, v in session.collected.items()},
        )
        self._reset(session)
        return self._reply(
            session,
            intents.START,
            f"Listo. Su número de expediente es {ticket.id}.\n"
            f"Estado: {ticket.status}. Una persona de {ticket.department} revisará la solicitud "
            "antes de darle curso. Guarde el número para consultar el estado.",
            ticket_id=ticket.id,
        )

    def _cancel(self, session: Session, reason: str) -> Reply:
        procedure = session.procedure
        assert procedure is not None
        at = "confirmation" if session.awaiting_confirmation else self._current_field(session).name
        self.audit.record(session.id, "procedure_cancelled", procedure=procedure.id, field=at, reason=reason)
        self._reset(session)
        return self._reply(session, intents.START, "Solicitud descartada. No se envió ni se guardó ningún dato.")

    @staticmethod
    def _reset(session: Session) -> None:
        session.procedure = None
        session.collected = {}
        session.attempts = 0
        session.awaiting_confirmation = False

    # -- other intents ------------------------------------------------------

    def _status(self, session: Session, ticket_id: str | None) -> Reply:
        if not ticket_id:
            example = f"{self.municipality['ticket_prefix']}-2026-000001"
            return self._reply(
                session, intents.STATUS, f"Para consultar un expediente, escriba su número (por ejemplo {example})."
            )
        ticket = self.ticketing.get(ticket_id)
        self.audit.record(session.id, "status_lookup", ticket=ticket_id, found=ticket is not None)
        if ticket is None:
            return self._reply(session, intents.STATUS, f"No encuentro el expediente {ticket_id}. Revise el número.")
        # Only non-personal fields are returned: knowing a ticket number is not proof of identity.
        return self._reply(
            session,
            intents.STATUS,
            f"Expediente {ticket.id} — {ticket.procedure_name}.\nEstado: {ticket.status}.\n"
            f"Dependencia: {ticket.department}.\nPresentado: {ticket.created_at[:10]}.",
            ticket_id=ticket.id,
        )

    def _welcome(self) -> str:
        listing = "\n".join(f"  • {p.name}" for p in self.procedures.values())
        notice = " (municipio ficticio de demostración)" if self.municipality.get("fictional") else ""
        return (
            f"Hola. Soy el asistente automático del {self.municipality['name']}{notice}. "
            "Puedo explicarle requisitos, plazos y costos citando la norma, y ayudarle a iniciar:\n"
            f"{listing}\n\nEscriba su pregunta, o «hablar con una persona» si prefiere atención humana."
        )

    def _handoff_text(self) -> str:
        return f"Con gusto. Puede recibir atención de una persona en {self.municipality['human_channel']}."

    def _reply(self, session: Session, intent: str, text: str, **extra: Any) -> Reply:
        return Reply(text=text, intent=intent, state=session.state, **extra)
