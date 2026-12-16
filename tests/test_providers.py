import json
from types import SimpleNamespace

import pytest

from govdesk.agent import GovDeskAgent
from govdesk.llm import ExtractiveProvider, citations_are_valid, provider_from_env
from govdesk.provider_anthropic import AnthropicProvider
from govdesk.provider_openai_compatible import OpenAICompatibleProvider


class Scripted:
    name = "scripted"

    def __init__(self, output):
        self.output = output

    def answer(self, question, passages):
        if isinstance(self.output, Exception):
            raise self.output
        return self.output


def ask(output):
    agent = GovDeskAgent.from_directory(provider=Scripted(output))
    reply = agent.handle("s", "¿Cuánto cuesta registrar un negocio?")
    return reply, agent.audit.events


def test_citation_check():
    assert citations_are_valid("Cuesta 1,500 pesos [1].", 2)
    assert not citations_are_valid("Cuesta 1,500 pesos.", 2)
    assert not citations_are_valid("Cuesta 1,500 pesos [3].", 2)


def test_grounded_generated_answer_is_used():
    reply, events = ask("La tasa es de 1,500 pesos para microempresas [1].")
    assert reply.text.startswith("La tasa es de 1,500 pesos")
    assert events[-1]["data"]["provider"] == "scripted"


@pytest.mark.parametrize("output", ["Cuesta 99 pesos, créame.", "Vea el artículo [7].", None, RuntimeError("down")])
def test_ungrounded_or_failed_generation_falls_back_to_quoting(output):
    reply, events = ask(output)
    assert reply.text.startswith("Según ORD-02-2024, Art. 3")
    assert "99 pesos" not in reply.text
    assert events[-1]["data"]["provider"] == "extractive"


def test_provider_from_env(monkeypatch):
    monkeypatch.delenv("GOVDESK_PROVIDER", raising=False)
    assert isinstance(provider_from_env(), ExtractiveProvider)
    monkeypatch.setenv("GOVDESK_PROVIDER", "nope")
    with pytest.raises(ValueError):
        provider_from_env()


def test_anthropic_provider_request_and_refusal():
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(
            stop_reason="end_turn",
            content=[SimpleNamespace(type="thinking"), SimpleNamespace(type="text", text=" Son 1,500 pesos [1]. ")],
        )

    client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(create=create)))
    provider = AnthropicProvider(client=client)
    passages = GovDeskAgent.from_directory().knowledge.passages[:1]
    assert provider.answer("¿Cuánto?", passages) == "Son 1,500 pesos [1]."
    assert calls[0]["model"] == "claude-opus-5-5"
    assert "[1] ORD-01-2024, Art. 1" in calls[0]["messages"][0]["content"]

    refusing = SimpleNamespace(
        beta=SimpleNamespace(
            messages=SimpleNamespace(create=lambda **_: SimpleNamespace(stop_reason="refusal", content=[]))
        )
    )
    assert AnthropicProvider(client=refusing).answer("¿Cuánto?", passages) is None


def test_openai_compatible_provider(monkeypatch):
    with pytest.raises(ValueError):
        OpenAICompatibleProvider(base_url="file:///etc", model="m")
    provider = OpenAICompatibleProvider(base_url="http://localhost:9/v1/", model="local-model")
    sent = {}

    def fake_post(payload):
        sent.update(payload)
        return json.loads('{"choices": [{"finish_reason": "stop", "message": {"content": "Gratis [1]."}}]}')

    monkeypatch.setattr(provider, "_post", fake_post)
    passages = GovDeskAgent.from_directory().knowledge.passages[:1]
    assert provider.answer("¿Cuánto?", passages) == "Gratis [1]."
    assert sent["model"] == "local-model" and sent["messages"][0]["role"] == "system"
    monkeypatch.setattr(
        provider, "_post", lambda payload: {"choices": [{"finish_reason": "length", "message": {"content": "x"}}]}
    )
    assert provider.answer("¿Cuánto?", passages) is None
