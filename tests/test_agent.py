from conftest import kinds
from govdesk.agent import GovDeskAgent
from govdesk.backends import PENDING_REVIEW
from govdesk.intent import classify
from govdesk.procedures import luhn_valid
from govdesk.stats import summarize


def say(agent, *messages, session="s1"):
    reply = None
    for message in messages:
        reply = agent.handle(session, message)
    return reply


def test_answers_with_citation_and_disclaimer(agent):
    reply = say(agent, "¿Cuánto cuesta registrar un negocio?")
    assert reply.citations[0]["citation"] == "ORD-02-2024, Art. 3"
    assert "1,500 pesos" in reply.text
    assert "asistente automático" in reply.text
    assert "answer" in kinds(agent)


def test_abstains_without_legal_basis(agent):
    reply = say(agent, "¿Cómo saco un pasaporte?")
    assert reply.citations == []
    assert "No encontré una norma" in reply.text
    assert "abstained" in kinds(agent) and "answer" not in kinds(agent)


def test_a_question_never_starts_a_procedure(agent):
    assert say(agent, "¿Cómo reporto un bache?").state == "idle"
    assert say(agent, "¿Puedo registrar mi negocio en línea?").state == "idle"


def test_full_procedure_requires_confirmation_and_human_review(agent):
    reply = say(agent, "Quiero reportar un bache", "bache", "Calle Duarte esquina 5")
    assert reply.state == "collecting"
    reply = say(agent, "809-555-0100")
    assert reply.state == "confirming" and "809-555-0100" in reply.text
    assert "ticket_created" not in kinds(agent)

    assert say(agent, "tal vez").state == "confirming"
    reply = say(agent, "sí")
    assert reply.state == "idle" and reply.ticket_id == "VE-" + reply.ticket_id[3:]
    ticket = agent.ticketing.get(reply.ticket_id)
    assert ticket.status == PENDING_REVIEW
    assert ticket.data == {"tipo": "bache", "direccion": "Calle Duarte esquina 5", "contacto": "809-555-0100"}


def test_declining_confirmation_files_nothing(agent):
    reply = say(agent, "Quiero reportar un bache", "2", "Calle Duarte esquina 5", "809-555-0100", "no")
    assert reply.state == "idle" and reply.ticket_id is None
    assert agent.ticketing.get("VE-2026-000001") is None
    assert "ticket_created" not in kinds(agent)


def test_cancel_mid_procedure(agent):
    reply = say(agent, "Quiero reportar un bache", "2", "cancelar")
    assert reply.state == "idle" and "descartada" in reply.text


def test_invalid_answers_reprompt_then_hand_off(agent):
    say(agent, "necesito registrar un negocio", "Colmado Lola", "colmado", "Calle 3 #12, Centro", "Lola Pérez")
    assert "no es válida" in say(agent, "123").text
    say(agent, "456")
    reply = say(agent, "789")
    assert reply.state == "idle" and "Oficina de Atención Ciudadana" in reply.text
    assert "ticket_created" not in kinds(agent)


def test_offer_after_answer_starts_procedure(agent):
    assert "¿Desea iniciar ahora" in say(agent, "¿Cuánto cuesta registrar un negocio?").text
    assert say(agent, "sí").state == "collecting"


def test_offer_expires_if_not_accepted(agent):
    say(agent, "¿Cuánto cuesta registrar un negocio?", "¿Cómo saco un pasaporte?")
    assert say(agent, "sí").state == "idle"


def test_status_lookup_hides_personal_data(agent):
    ticket_id = say(agent, "Quiero reportar un bache", "2", "Calle Duarte esquina 5", "809-555-0100", "si").ticket_id
    reply = say(agent, f"¿cómo va el expediente {ticket_id.lower()}?", session="otra-persona")
    assert "pendiente de revisión humana" in reply.text
    assert "809" not in reply.text and "Duarte" not in reply.text
    assert "No encuentro" in say(agent, "VE-2020-999999").text


def test_handoff_and_greeting(agent):
    assert say(agent, "quiero hablar con una persona").intent == "handoff"
    assert "municipio ficticio" in say(agent, "hola").text


def test_audit_log_never_contains_personal_data(agent):
    assert luhn_valid("00100000009")
    say(
        agent,
        "necesito registrar un negocio", "Colmado Lola", "colmado", "Calle 3 #12, Centro",
        "Lola Pérez Santana", "00100000009", "809-555-0100", "sí",
    )  # fmt: skip
    assert "ticket_created" in kinds(agent)
    dump = str(agent.audit.events)
    for secret in ["Lola Pérez Santana", "00100000009", "001-0000000-9", "809-555-0100"]:
        assert secret not in dump
    assert "Colmado Lola" in dump  # non-personal fields stay auditable


def test_sessions_are_isolated(agent):
    say(agent, "Quiero reportar un bache", session="a")
    assert say(agent, "hola", session="b").state == "idle"
    assert say(agent, "2", session="a").state == "collecting"


def test_intent_rules(agent):
    def kind(message):
        return classify(message, agent.procedures, "VE").kind

    assert kind("Quiero solicitar el retiro de un colchón") == "start"
    assert kind("deseo pedir información pública sobre contratos") == "start"
    assert kind("¿Qué necesito para registrar un negocio?") == "info"
    assert kind("mi expediente es VE-2026-000123") == "status"
    assert kind("quiero hacer algo") == "info"


def test_stats_report_friction(agent):
    say(agent, "Quiero reportar un bache", "2", "cancelar", session="a")
    say(agent, "Quiero reportar un bache", "9", session="b")  # invalid answer, then silence
    say(agent, "¿Cómo saco un pasaporte?", session="c")
    summary = summarize(agent.audit.events)
    entry = summary["procedures"]["reporte-averia"]
    assert (entry["started"], entry["cancelled"], entry["abandoned"]) == (2, 1, 1)
    assert entry["dropped_at"] == {"direccion": 1, "tipo": 1}
    assert entry["rejected"] == {"tipo": 1}
    assert summary["questions_without_legal_basis"] == 1


def test_persistence_roundtrip(tmp_path):
    paths = {"audit_path": tmp_path / "audit.jsonl", "tickets_path": tmp_path / "tickets.json"}
    first = GovDeskAgent.from_directory(**paths)
    ticket_id = say(first, "Quiero reportar un bache", "2", "Calle Duarte esquina 5", "809-555-0100", "si").ticket_id
    second = GovDeskAgent.from_directory(**paths)
    assert second.ticketing.get(ticket_id).data["tipo"] == "bache"
    assert second.audit.events[-1]["kind"] == "ticket_created"
