"""Configuración del chatbot leída desde variables de entorno."""
from __future__ import annotations

import os
from dataclasses import dataclass, fields, replace
from pathlib import Path

from dotenv import load_dotenv

# El archivo .env solo aplica al entorno local (Docker inyecta sus propias vars).
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass(frozen=True)
class Settings:
    mode: str = "mock"                 # mock | cloud
    token: str = ""                    # WHATSAPP_TOKEN
    phone_id: str = ""                 # WHATSAPP_PHONE_ID
    verify_token: str = "idc-demo"     # WHATSAPP_VERIFY_TOKEN
    db_backend: str = "sqlite"         # sqlite | mysql  (DB_BACKEND)
    db_path: str = "./data/idc.db"     # DB_PATH (solo sqlite)
    db_dsn: str = ""                   # DB_DSN mysql://usuario:clave@host:3306/base
    identity_mode: str = "secure"      # secure | dni_only
    tz: str = "America/Lima"           # TZ
    student_source: str = "sqlite"     # sqlite | external
    external_db_dsn: str = ""          # EXTERNAL_DB_DSN
    kb_threshold: float = 0.35         # KB_THRESHOLD
    llm_provider: str = "none"         # LLM_PROVIDER
    llm_api_key: str = ""              # LLM_API_KEY
    llm_model: str = ""                # LLM_MODEL
    llm_base_url: str = ""             # LLM_BASE_URL
    llm_timeout: float = 20.0          # LLM_TIMEOUT
    llm_max_tokens: int = 220          # LLM_MAX_TOKENS
    llm_temperature: float = 0.2       # LLM_TEMPERATURE


PROVIDERS = {"none", "zen", "gemini", "groq", "openrouter", "custom"}
NUMERIC = {"kb_threshold": float, "llm_timeout": float,
           "llm_temperature": float, "llm_max_tokens": int}

ENV_KEYS = {
    "mode": "WHATSAPP_MODE",
    "token": "WHATSAPP_TOKEN",
    "phone_id": "WHATSAPP_PHONE_ID",
    "verify_token": "WHATSAPP_VERIFY_TOKEN",
    "db_backend": "DB_BACKEND",
    "db_path": "DB_PATH",
    "db_dsn": "DB_DSN",
    "identity_mode": "IDENTITY_MODE",
    "tz": "TZ",
    "student_source": "STUDENT_SOURCE",
    "external_db_dsn": "EXTERNAL_DB_DSN",
    "kb_threshold": "KB_THRESHOLD",
    "llm_provider": "LLM_PROVIDER",
    "llm_api_key": "LLM_API_KEY",
    "llm_model": "LLM_MODEL",
    "llm_base_url": "LLM_BASE_URL",
    "llm_timeout": "LLM_TIMEOUT",
    "llm_max_tokens": "LLM_MAX_TOKENS",
    "llm_temperature": "LLM_TEMPERATURE",
}


def load_settings(env: dict[str, str] | None = None) -> Settings:
    """Construye Settings con defaults y valida las opciones cerradas."""
    source = os.environ if env is None else env
    values: dict[str, object] = {}
    for field in fields(Settings):
        raw = source.get(ENV_KEYS[field.name])
        if raw is None or raw == "":
            continue
        caster = NUMERIC.get(field.name)
        if caster is None:
            values[field.name] = raw
            continue
        try:
            values[field.name] = caster(raw)
        except ValueError as exc:
            raise ValueError(f"{ENV_KEYS[field.name]} no es numérico: {raw}") from exc

    settings = Settings(**values)  # type: ignore[arg-type]
    if settings.mode not in {"mock", "cloud"}:
        raise ValueError(f"WHATSAPP_MODE inválido: {settings.mode}")
    if settings.db_backend not in {"sqlite", "mysql"}:
        raise ValueError(f"DB_BACKEND inválido: {settings.db_backend}")
    if settings.db_backend == "mysql" and not settings.db_dsn:
        raise ValueError("Falta DB_DSN para DB_BACKEND=mysql")
    if settings.identity_mode not in {"secure", "dni_only"}:
        raise ValueError(f"IDENTITY_MODE inválido: {settings.identity_mode}")
    if settings.student_source not in {"sqlite", "external"}:
        raise ValueError(f"STUDENT_SOURCE inválido: {settings.student_source}")
    provider = settings.llm_provider.strip().lower()
    if provider not in PROVIDERS:
        raise ValueError(f"LLM_PROVIDER inválido: {settings.llm_provider}")
    if provider != "none" and not settings.llm_api_key:
        if provider != "zen":
            raise ValueError(
                f"Falta LLM_API_KEY para el proveedor '{provider}'. "
                "Defínela en el entorno o usa LLM_PROVIDER=none.")
        settings = replace(settings, llm_api_key="public")
    return settings

