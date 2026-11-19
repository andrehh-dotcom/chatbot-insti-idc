"""Pruebas del cliente LLM con transporte simulado: sin red ni claves reales."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings, load_settings  # noqa: E402
from app.llm import LLMError, NullLLM, OpenAICompatLLM, build_llm  # noqa: E402


def make_llm(handler) -> OpenAICompatLLM:
    return OpenAICompatLLM(
        "groq", "https://example.test/v1", "demo-model", "test-key",
        timeout=5.0, max_tokens=32, temperature=0.1,
        transport=httpx.MockTransport(handler))


def test_respuesta_valida_devuelve_contenido():
    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://example.test/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer test-key"
        assert request.headers["user-agent"] == "chatbot-insti/0.1"
        body = json.loads(request.content)
        assert body["model"] == "demo-model"
        assert body["max_tokens"] == 32
        assert body["messages"][0] == {"role": "system", "content": "sistema"}
        return httpx.Response(200, json={"choices": [
            {"message": {"content": "  Hola, soy el asistente.  "}}]})

    assert make_llm(handler).complete("sistema", "pregunta") == "Hola, soy el asistente."


def test_http_500_devuelve_none():
    llm = make_llm(lambda request: httpx.Response(500, json={"error": "boom"}))
    assert llm.complete("s", "u") is None


def test_cortacircuitos_no_llama_tras_dos_fallos():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        return httpx.Response(503)

    llm = make_llm(handler)
    assert llm.complete("s", "u") is None
    assert llm.complete("s", "u") is None
    assert llm.complete("s", "u") is None  # cortocircuito: 60 s sin llamar
    assert calls["n"] == 2


def test_respuesta_vacia_devuelve_none():
    llm = make_llm(lambda request: httpx.Response(200, json={
        "choices": [{"message": {"content": "   "}}]}))
    assert llm.complete("s", "u") is None


def test_build_llm_none():
    llm = build_llm(Settings())
    assert isinstance(llm, NullLLM)
    assert llm.provider == "none"


def test_build_llm_resuelve_preset_groq_y_override():
    llm = build_llm(Settings(llm_provider="groq", llm_api_key="k"))
    assert llm.provider == "groq"
    assert llm.base_url == "https://api.groq.com/openai/v1"
    assert llm.model == "openai/gpt-oss-120b"
    otro = build_llm(Settings(llm_provider="openrouter", llm_api_key="k",
                              llm_model="otro/modelo"))
    assert otro.model == "otro/modelo"


def test_build_llm_custom_sin_url_falla():
    with pytest.raises(LLMError, match="LLM_BASE_URL"):
        build_llm(Settings(llm_provider="custom", llm_api_key="k",
                           llm_model="modelo"))


def test_config_zen_sin_key_usa_public():
    assert load_settings({"LLM_PROVIDER": "zen"}).llm_api_key == "public"


def test_config_otro_proveedor_sin_key_falla():
    with pytest.raises(ValueError, match="LLM_API_KEY"):
        load_settings({"LLM_PROVIDER": "groq"})


def test_config_provider_invalido_y_numerico():
    with pytest.raises(ValueError, match="LLM_PROVIDER"):
        load_settings({"LLM_PROVIDER": "openai"})
    with pytest.raises(ValueError, match="LLM_MAX_TOKENS"):
        load_settings({"LLM_MAX_TOKENS": "muchos"})
