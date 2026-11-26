"""Enrutador de sesiones: menús, base de conocimiento y derivación."""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from . import assistant, menus
from .config import Settings
from .flows import (OPCIONES, Reply, derive, log_event, postulante,
                    privacy_refusal, second_factor, student_dni)
from .llm import NullLLM
from .rag import KnowledgeBase, normalize
from .repositories import StudentRepository

MENU_STATES = frozenset(menus.MENUS)
MENU_KEYS = {"1", "2", "3", "4", "5", "postulante", "estudiante", "egresado",
             "informacion", "informacion general"}


class Router:
    def __init__(self, conn, repo: StudentRepository, settings: Settings,
                 kb: KnowledgeBase | None = None, now=None, llm=None):
        self.conn, self.repo, self.settings = conn, repo, settings
        self.kb = kb or KnowledgeBase(threshold=settings.kb_threshold)
        self.llm = llm or NullLLM()
        self.now = now or (lambda: datetime.now(ZoneInfo(settings.tz)))
        self.sessions: dict[str, dict] = {}

    def reset(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)

    def handle(self, session_id: str, text: str) -> Reply:
        s = self.sessions.setdefault(session_id, {
            "id": session_id, "estado": "inicio", "datos": {}, "fallos": 0,
            "perfil": "desconocido"})
        txt = (text or "").strip()
        low = normalize(txt)
        # Botones de la UI: "1. Postulante" -> "1" cuando el estado espera un menú.
        partes = low.split()
        if (len(partes) > 1 and partes[0] in {"1", "2", "3", "4", "5"}
                and s["estado"] in {"inicio", "menu", *MENU_STATES}):
            low = partes[0]
        if not txt:  # sin texto no hay nada que enrutar
            return Reply("No recibí texto. " + OPCIONES)
        refusal = privacy_refusal(txt)
        if refusal:
            log_event(self.conn, s, "privacy", "bloqueado")
            return Reply(refusal, source="privacy")
        if low in {"menu", "inicio", "hola", "0"}:
            return self._welcome(s)
        if "asesor" in low or low in {"humano", "persona"}:
            return derive(self.conn, s, "Admisión", self.now())
        if s["estado"] == "inicio":
            s["estado"] = "menu"  # pregunta libre desde el saludo va a KB/LLM
            if (low not in MENU_KEYS and self.llm.provider == "none"
                    and not self.kb.search(txt)[0]):
                return self._welcome(s)
        if s["estado"] == "postulante_datos":
            return postulante(self.conn, s, txt)
        if s["estado"] == "estudiante_dni":
            return student_dni(self.conn, self.repo, self.settings, s, txt,
                               self.now())
        if s["estado"] == "estudiante_segundo_factor":
            return second_factor(self.conn, s, txt, self.now())
        if s["estado"] == "humano":
            if s["datos"].get("esperando_area"):
                return self._area(s, low)
            return Reply("Ya registramos tu solicitud. Un asesor te contactará. "
                         "Escribe *menú* para volver.")
        if s["estado"] in MENU_STATES:
            reply = menus.handle(s["estado"], low, self.conn, s, self.now(),
                                 self.kb)
            return reply or self._submenu_fallback(s, txt)
        return self._menu(s, low, txt)

    def _welcome(self, s: dict) -> Reply:
        s["estado"] = "menu"
        return Reply("¡Hola! Soy el asistente virtual del IDC. ¿En qué te ayudo?\n\n"
                     + OPCIONES + "\n\nResponde con el número de tu opción.",
                     source="menu")

    def _menu(self, s: dict, low: str, txt: str) -> Reply:
        if s["estado"] == "menu":
            if low in {"1", "postulante"}:
                s.update(estado="postulante_datos", perfil="postulante",
                         datos={"paso": "nombre"})
                return Reply("Vamos a registrar tu interés. ¿Cuál es tu nombre completo?")
            if low in {"2", "estudiante"}:
                s.update(estado="estudiante_dni", perfil="estudiante",
                         datos={"intentos": 0})
                return Reply("Escribe tu DNI de 8 dígitos.")
            if low in {"3", "egresado"}:
                s["estado"] = "egresado_menu"
                return Reply(menus.EGRESADO, source="menu")
            if low in {"4", "informacion", "informacion general"}:
                s["estado"] = "info_menu"
                return Reply(menus.INFO, source="menu")
            if low == "5":
                return derive(self.conn, s, "Admisión", self.now())
        return self._fallback(s, txt)

    def _submenu_fallback(self, s: dict, txt: str) -> Reply:
        """Texto libre dentro de un submenú: KB, LLM o repetir menú (sin fallos)."""
        answer, _ = self.kb.search(txt)
        if answer:
            log_event(self.conn, s, "kb_consulta", "resuelto")
            return Reply(answer, source="kb")
        if self.llm.provider != "none":
            texto = assistant.answer(self.llm, self.kb, self.conn, txt)
            if texto:
                log_event(self.conn, s, "llm", "resuelto")
                return Reply(texto, source="llm")
        log_event(self.conn, s, f"menu:{s['estado']}", "no_entendido")
        return Reply("No entendí esa opción.\n\n" + menus.text(s["estado"]),
                     source="menu")

    def _area(self, s: dict, low: str) -> Reply:
        if low in {"1", "admision"}:
            return derive(self.conn, s, "Admisión", self.now())
        if low in {"2", "secretaria"}:
            return derive(self.conn, s, "Secretaría", self.now())
        return Reply("Responde 1 para Admisión o 2 para Secretaría.", source="menu")

    def _fallback(self, s: dict, txt: str) -> Reply:
        answer, score = self.kb.search(txt)
        if answer:
            s["fallos"] = 0
            log_event(self.conn, s, "kb_consulta", "resuelto")
            return Reply(answer, source="kb")
        texto = (assistant.answer(self.llm, self.kb, self.conn, txt)
                 if self.llm.provider != "none" else None)
        if texto:
            s["fallos"] = 0
            log_event(self.conn, s, "llm", "resuelto")
            return Reply(texto, source="llm")
        s["fallos"] += 1
        log_event(self.conn, s, "fallback", f"score:{score:.2f}")
        if s["fallos"] >= 2:
            s["estado"] = "humano"
            s["datos"]["esperando_area"] = True
            return Reply("No logré entenderte. ¿Te derivo con un asesor?\n"
                         "1. Admisión\n2. Secretaría", ["Admisión", "Secretaría"],
                         source="fallback")
        return Reply("No entendí tu mensaje. ¿Puedes reformularlo? "
                     "También puedes escribir *menú*.", source="fallback")
