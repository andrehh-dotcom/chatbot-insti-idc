"""Enrutador de sesiones: menús, base de conocimiento y derivación."""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from .config import Settings
from .flows import (OPCIONES, Reply, derive, is_office_hours, log_event,
                    postulante, second_factor, student_dni)
from .rag import KnowledgeBase, normalize
from .repositories import StudentRepository


class Router:
    def __init__(self, conn, repo: StudentRepository, settings: Settings,
                 kb: KnowledgeBase | None = None, now=None):
        self.conn = conn
        self.repo = repo
        self.settings = settings
        self.kb = kb or KnowledgeBase(threshold=settings.kb_threshold)
        tz = ZoneInfo(settings.tz)
        self.now = now or (lambda: datetime.now(tz))
        self.sessions: dict[str, dict] = {}

    def reset(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)

    def handle(self, session_id: str, text: str) -> Reply:
        s = self.sessions.setdefault(session_id, {
            "id": session_id, "estado": "inicio", "datos": {},
            "fallos": 0, "perfil": "desconocido"})
        txt = (text or "").strip()
        low = normalize(txt)
        if not txt:
            return Reply("No recibí texto. " + OPCIONES)
        if low in {"menu", "inicio", "hola"}:
            return self._welcome(s)
        if "asesor" in low or low == "humano":
            return derive(self.conn, s, "Admisión", self.now())
        if s["estado"] == "inicio":
            s["estado"] = "menu"
            if low not in {"1", "2", "3", "4", "postulante", "estudiante",
                           "egresado", "informacion", "informacion general"}:
                return self._welcome(s)
        if s["estado"] == "postulante_datos":
            return postulante(self.conn, s, txt)
        if s["estado"] == "estudiante_dni":
            return student_dni(self.conn, self.repo, self.settings, s, txt, self.now())
        if s["estado"] == "estudiante_segundo_factor":
            return second_factor(self.conn, s, txt, self.now())
        if s["estado"] == "humano":
            if s["datos"].get("esperando_area"):
                return self._area(s, low)
            return Reply("Ya registramos tu solicitud. Un asesor te contactará. "
                         "Escribe *menú* para volver.")
        return self._menu(s, low, txt)

    def _welcome(self, s: dict) -> Reply:
        s["estado"] = "menu"
        return Reply("¡Hola! Soy el asistente virtual del IDC. ¿En qué te ayudo?\n\n"
                     + OPCIONES + "\n\nResponde con el número de tu opción.")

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
                return Reply("Egresado IDC:\n1. Bolsa de trabajo\n"
                             "2. Trámite de titulación\n3. Volver al menú")
            if low in {"4", "informacion", "informacion general"}:
                s["estado"] = "info_menu"
                return Reply("Información general:\n1. Carreras\n2. Admisión\n"
                             "3. Costos\n4. Horarios y ubicación\n5. Volver")
        elif s["estado"] == "egresado_menu":
            if low in {"1", "bolsa", "trabajo"}:
                return self._kb(s, "bolsa")
            if low in {"2", "titulacion", "titulo"}:
                return self._kb(s, "titulacion")
            if low in {"3", "volver"}:
                return self._welcome(s)
        elif s["estado"] == "info_menu":
            if low == "1":
                return self._kb(s, "carreras")
            if low == "2":
                return self._kb(s, "admision")
            if low == "3":
                return self._kb(s, "costos")
            if low == "4":
                return self._kb_multi(s, "horarios", "ubicacion")
            if low in {"5", "volver"}:
                return self._welcome(s)
        return self._fallback(s, txt)

    def _kb(self, s: dict, entry_id: str) -> Reply:
        entry = self.kb.get(entry_id)
        if entry is None:
            return Reply("PENDIENTE: información no disponible.")
        s["fallos"] = 0
        log_event(self.conn, s, f"kb:{entry_id}", "resuelto")
        return Reply(entry["respuesta"])

    def _kb_multi(self, s: dict, *ids: str) -> Reply:
        parts = [e["respuesta"] for e in (self.kb.get(i) for i in ids) if e]
        if not parts:
            return Reply("PENDIENTE: información no disponible.")
        s["fallos"] = 0
        log_event(self.conn, s, "kb:" + ",".join(ids), "resuelto")
        return Reply("\n\n".join(parts))

    def _area(self, s: dict, low: str) -> Reply:
        if low in {"1", "admision"}:
            return derive(self.conn, s, "Admisión", self.now())
        if low in {"2", "secretaria"}:
            return derive(self.conn, s, "Secretaría", self.now())
        return Reply("Responde 1 para Admisión o 2 para Secretaría.")

    def _fallback(self, s: dict, txt: str) -> Reply:
        answer, score = self.kb.search(txt)
        if answer:
            s["fallos"] = 0
            log_event(self.conn, s, "kb_consulta", "resuelto")
            return Reply(answer)
        s["fallos"] += 1
        log_event(self.conn, s, "fallback", f"score:{score:.2f}")
        if s["fallos"] >= 2:
            s["estado"] = "humano"
            s["datos"]["esperando_area"] = True
            return Reply("No logré entenderte. ¿Te derivo con un asesor?\n"
                         "1. Admisión\n2. Secretaría", ["Admisión", "Secretaría"])
        return Reply("No entendí tu mensaje. ¿Puedes reformularlo? "
                     "También puedes escribir *menú*.")
