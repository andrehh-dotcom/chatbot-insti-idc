"""Pruebas de la API web: home, chat y validación, con LLM desactivado."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app.main as main_module  # noqa: E402
from app.config import Settings  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main_module, "load_settings", lambda: Settings(
        db_path=str(tmp_path / "api.db"), llm_provider="none"))
    with TestClient(app) as test_client:
        yield test_client


def test_home_sirve_la_ui(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "Chatbot IDC" in res.text


def test_chat_hola_responde_menu(client):
    res = client.post("/api/chat", json={"session_id": "t1", "message": "hola"})
    assert res.status_code == 200
    data = res.json()
    assert data["source"] == "menu"
    assert "Postulante" in data["reply"]
    assert data["provider"] == "none"
    assert data["buttons"]  # el menú raíz ofrece opciones clicables


def test_chat_carreras_usa_kb(client):
    res = client.post("/api/chat", json={"session_id": "t2", "message": "carreras"})
    assert res.status_code == 200
    data = res.json()
    assert data["source"] == "kb"
    assert "Diseño de Modas" in data["reply"]


def test_chat_mensaje_vacio_400(client):
    res = client.post("/api/chat", json={"session_id": "t3", "message": "   "})
    assert res.status_code == 400


def test_healthz_incluye_llm(client):
    data = client.get("/healthz").json()
    assert data["llm"] == "none"
    assert data["status"] == "ok"
