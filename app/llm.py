"""Capa LLM remota conmutable: presets OpenAI-compatibles, cliente y cortacircuitos."""
from __future__ import annotations

import logging
import time

import httpx

logger = logging.getLogger("idc.llm")

PRESETS: dict[str, tuple[str, str]] = {
    "zen": ("https://opencode.ai/zen/v1", "deepseek-v4.1-flash-free"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/",
               "gemini-2.5-flash"),
    "groq": ("https://api.groq.com/openai/v1", "openai/gpt-oss-120b"),
    "openrouter": ("https://openrouter.ai/api/v1", "openrouter/free"),
}
FAIL_LIMIT = 2
COOLDOWN_S = 60.0


class LLMError(Exception):
    """Configuración inválida de la capa LLM."""


class LLM:
    provider = "none"

    def complete(self, system: str, user: str) -> str | None:
        return None


class NullLLM(LLM):
    """Sin proveedor: el bot responde solo con el motor determinista."""


class OpenAICompatLLM(LLM):
    def __init__(self, provider: str, base_url: str, model: str, api_key: str,
                 timeout: float = 20.0, max_tokens: int = 220,
                 temperature: float = 0.2,
                 transport: httpx.BaseTransport | None = None):
        self.provider = provider
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self._client = httpx.Client(
            timeout=timeout, transport=transport,
            headers={"Authorization": f"Bearer {api_key}",
                     "User-Agent": "chatbot-insti/0.1"})
        self._fails = 0
        self._blocked_until = 0.0

    def _failed(self, detail: str) -> None:
        self._fails += 1
        if self._fails >= FAIL_LIMIT:
            self._blocked_until = time.monotonic() + COOLDOWN_S
        logger.warning("LLM %s falló (%s); fallos seguidos: %d",
                       self.provider, detail, self._fails)
        return None

    def complete(self, system: str, user: str) -> str | None:
        if self._fails >= FAIL_LIMIT:
            if time.monotonic() < self._blocked_until:
                return None
            self._fails = 0  # ventana de 60 s cumplida: reintentar
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
        }
        try:
            resp = self._client.post(f"{self.base_url}/chat/completions",
                                     json=payload)
        except httpx.HTTPError as exc:
            return self._failed(type(exc).__name__)
        if resp.status_code >= 400:
            return self._failed(f"HTTP {resp.status_code}")
        try:
            content = resp.json()["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError):
            return self._failed("respuesta ilegible")
        text = (content or "").strip()
        if not text:
            return self._failed("respuesta vacía")
        self._fails = 0
        return text


def build_llm(settings, transport: httpx.BaseTransport | None = None) -> LLM:
    """Resuelve provider -> preset (o env) y devuelve el cliente adecuado."""
    provider = (settings.llm_provider or "none").strip().lower()
    if provider == "none":
        return NullLLM()
    base_url, model = PRESETS.get(provider, ("", ""))
    base_url = (settings.llm_base_url or "").strip() or base_url
    model = (settings.llm_model or "").strip() or model
    if not base_url or not model:
        faltan = [name for name, value in (("LLM_BASE_URL", base_url),
                                           ("LLM_MODEL", model)) if not value]
        raise LLMError(f"proveedor '{provider}' requiere {' y '.join(faltan)}")
    return OpenAICompatLLM(provider, base_url, model, settings.llm_api_key,
                           timeout=settings.llm_timeout,
                           max_tokens=settings.llm_max_tokens,
                           temperature=settings.llm_temperature,
                           transport=transport)
