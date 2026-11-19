"""Configuración del chatbot leída desde variables de entorno."""
from __future__ import annotations

import os
from dataclasses import dataclass, fields


@dataclass(frozen=True)
class Settings:
    mode: str = "mock"                 # mock | cloud
    token: str = ""                    # WHATSAPP_TOKEN
    phone_id: str = ""                 # WHATSAPP_PHONE_ID
    verify_token: str = "idc-demo"     # WHATSAPP_VERIFY_TOKEN
    db_path: str = "./data/idc.db"     # DB_PATH
    identity_mode: str = "secure"      # secure | dni_only
    tz: str = "America/Lima"           # TZ
    student_source: str = "sqlite"     # sqlite | external
    external_db_dsn: str = ""          # EXTERNAL_DB_DSN
    kb_threshold: float = 0.35         # KB_THRESHOLD


ENV_KEYS = {
    "mode": "WHATSAPP_MODE",
    "token": "WHATSAPP_TOKEN",
    "phone_id": "WHATSAPP_PHONE_ID",
    "verify_token": "WHATSAPP_VERIFY_TOKEN",
    "db_path": "DB_PATH",
    "identity_mode": "IDENTITY_MODE",
    "tz": "TZ",
    "student_source": "STUDENT_SOURCE",
    "external_db_dsn": "EXTERNAL_DB_DSN",
    "kb_threshold": "KB_THRESHOLD",
}


def load_settings(env: dict[str, str] | None = None) -> Settings:
    """Construye Settings con defaults y valida las opciones cerradas."""
    source = os.environ if env is None else env
    values: dict[str, object] = {}
    for field in fields(Settings):
        raw = source.get(ENV_KEYS[field.name])
        if raw is None or raw == "":
            continue
        values[field.name] = float(raw) if field.name == "kb_threshold" else raw

    settings = Settings(**values)  # type: ignore[arg-type]
    if settings.mode not in {"mock", "cloud"}:
        raise ValueError(f"WHATSAPP_MODE inválido: {settings.mode}")
    if settings.identity_mode not in {"secure", "dni_only"}:
        raise ValueError(f"IDENTITY_MODE inválido: {settings.identity_mode}")
    if settings.student_source not in {"sqlite", "external"}:
        raise ValueError(f"STUDENT_SOURCE inválido: {settings.student_source}")
    return settings
