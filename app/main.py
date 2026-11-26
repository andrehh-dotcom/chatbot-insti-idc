"""API FastAPI: webhook de WhatsApp, chat web y healthcheck."""
from __future__ import annotations

import logging
import re
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import db
from .config import load_settings
from .llm import build_llm
from .repositories import build_student_repository
from .router import Router
from .whatsapp import build_sender

logger = logging.getLogger("idc.bot")
ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = load_settings()
    destino = settings.db_dsn if settings.db_backend == "mysql" else settings.db_path
    conn = db.connect(destino, settings.db_backend)
    db.init_db(conn)
    db.seed_db(conn)
    app.state.settings = settings
    app.state.conn = conn
    app.state.llm = build_llm(settings)
    app.state.router = Router(conn, build_student_repository(conn, settings),
                              settings, llm=app.state.llm)
    app.state.sender = build_sender(settings)
    logger.info("IDC bot iniciado en modo %s (DB %s) con LLM %s",
                settings.mode, settings.db_backend, settings.llm_provider)
    yield
    conn.close()


app = FastAPI(title="Chatbot IDC WhatsApp", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatIn(BaseModel):
    session_id: str = "web"
    message: str = ""


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/chat")
def chat(body: ChatIn, request: Request):
    text = body.message.strip()
    if not text:
        raise HTTPException(status_code=400, detail="message no puede estar vacío")
    router: Router = request.app.state.router
    reply = router.handle(body.session_id or "web", text)
    botones = reply.buttons
    if not botones and reply.source == "menu":
        botones = [m.group(0).strip() for m in
                   re.finditer(r"(?m)^\s*\d+\.\s*.+$", reply.text)]
    return {"reply": reply.text, "source": reply.source,
            "provider": request.app.state.settings.llm_provider,
            "buttons": botones[:6]}


@app.get("/webhook")
def verify(request: Request):
    query = request.query_params
    settings = request.app.state.settings
    if (query.get("hub.mode") == "subscribe"
            and query.get("hub.verify_token") == settings.verify_token):
        return PlainTextResponse(query.get("hub.challenge", ""))
    return PlainTextResponse("forbidden", status_code=403)


def _text_of(message: dict) -> str | None:
    """Texto del mensaje; admite texto plano y respuestas de botón o lista."""
    kind = message.get("type")
    if kind == "text":
        return (message.get("text") or {}).get("body", "")
    if kind == "interactive":
        interactive = message.get("interactive") or {}
        reply = interactive.get("button_reply") or interactive.get("list_reply") or {}
        return reply.get("title") or reply.get("id")
    return None


def _messages(payload: dict):
    for entry in payload.get("entry", []) or []:
        for change in entry.get("changes", []) or []:
            value = change.get("value", {}) or {}
            for message in value.get("messages", []) or []:
                yield message


@app.post("/webhook")
async def receive(request: Request):
    payload = await request.json()
    router: Router = request.app.state.router
    sender = request.app.state.sender
    for message in _messages(payload):
        sender_id = message.get("from", "")
        if not sender_id:
            continue
        text = _text_of(message)
        if text is None:
            sender.send_text(sender_id, "Por ahora solo entiendo mensajes de texto.")
            continue
        reply = router.handle(sender_id, text)
        if reply.buttons:
            sender.send_buttons(sender_id, reply.text, reply.buttons)
        else:
            sender.send_text(sender_id, reply.text)
    return {"status": "ok"}  # incluye statuses ignorados


@app.get("/healthz")
def health(request: Request):
    settings = request.app.state.settings
    return {
        "status": "ok",
        "mode": settings.mode,
        "db": settings.db_backend,
        "identity_mode": settings.identity_mode,
        "tz": settings.tz,
        "llm": settings.llm_provider,
        "sessions": len(request.app.state.router.sessions),
    }
