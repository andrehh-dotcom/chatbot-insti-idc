"""Pruebas de RAG y del enrutador con LLM simulado (sin red)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import db  # noqa: E402
from app.assistant import build_context  # noqa: E402
from app.config import Settings  # noqa: E402
from app.llm import OpenAICompatLLM  # noqa: E402
from app.rag import KnowledgeBase  # noqa: E402
from app.repositories import SqliteStudentRepository  # noqa: E402
from app.router import Router  # noqa: E402


def fake_llm(handler) -> OpenAICompatLLM:
    return OpenAICompatLLM("groq", "https://example.test/v1", "demo", "test-key",
                           transport=httpx.MockTransport(handler))


def test_build_context_formato_y_parametros(tmp_path):
    conn = db.connect(tmp_path / "ctx.db")
    db.init_db(conn)
    db.seed_db(conn)
    ctx = build_context(KnowledgeBase(), "carreras", conn=conn)
    assert "P: ¿Qué carreras ofrece el IDC?" in ctx
    assert "Fuente: Documento IDC - Oferta académica" in ctx
    assert "Estado: confirmado" in ctx
    assert "tarifario: PENDIENTE-IDC" in ctx
    conn.close()


def test_router_usa_llm_si_la_kb_no_cubre(tmp_path):
    conn = db.connect(tmp_path / "bot.db")
    db.init_db(conn)
    db.seed_db(conn)
    visto = {}

    def handler(request):
        visto["messages"] = json.loads(request.content)["messages"]
        return httpx.Response(200, json={"choices": [
            {"message": {"content": "No tengo ese dato; puedo derivarte a Admisión."}}]})

    settings = Settings(db_path=str(tmp_path / "bot.db"),
                        llm_provider="groq", llm_api_key="k")
    router = Router(conn, SqliteStudentRepository(conn), settings,
                    llm=fake_llm(handler))
    reply = router.handle("s1", "hay convenios con empresas")
    assert reply.source == "llm"
    assert "Admisión" in reply.text
    assert "Instituto de Diseño" in visto["messages"][0]["content"]
    assert visto["messages"][1]["content"].startswith("CONTEXTO:")
    rows = [r["intencion"] for r in conn.execute("SELECT intencion FROM logs")]
    assert "llm" in rows
    conn.close()


def test_router_sin_llm_mantiene_el_fallback(tmp_path):
    conn = db.connect(tmp_path / "off.db")
    db.init_db(conn)
    db.seed_db(conn)
    router = Router(conn, SqliteStudentRepository(conn), Settings())
    router.handle("s2", "hola")
    reply = router.handle("s2", "xilofono verde")
    assert reply.source == "fallback"
    assert router.sessions["s2"]["fallos"] == 1
    conn.close()
