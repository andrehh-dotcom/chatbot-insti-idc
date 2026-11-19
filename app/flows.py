"""Flujos de conversación: postulante, estudiante y derivación humana."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime

from .config import Settings
from .db import create_lead, create_ticket, log_query
from .repositories import StudentRepository

CARRERAS = ("Diseño Publicitario", "Diseño de Modas",
            "Diseño de Interiores", "Comunicación Audiovisual")
OPCIONES = ("1. Postulante\n2. Estudiante\n3. Egresado\n"
            "4. Información general\n5. Hablar con una persona")


@dataclass
class Reply:
    text: str
    buttons: list[str] = field(default_factory=list)
    source: str = "flow"


def is_office_hours(now: datetime) -> bool:
    """L-V 08:00-13:00 y 17:00-21:30 (hora local)."""
    minutes = now.hour * 60 + now.minute
    return now.weekday() < 5 and (480 <= minutes < 780 or 1020 <= minutes < 1290)


def hash_dni(dni: str) -> str:
    return "dni:" + hashlib.sha256(dni.encode()).hexdigest()[:16]


PERSONAL_RE = re.compile(
    r"\b(notas?|promedios?|deudas?|pagos?|matr[ií]cula|expediente|r[eé]cord)\b",
    re.IGNORECASE)
DNI_RE = re.compile(r"(?<!\d)\d{8}(?!\d)")


def privacy_refusal(text: str) -> str | None:
    """Bloquea pedidos de datos personales que incluyan un DNI, sin depender del LLM."""
    if DNI_RE.search(text) and PERSONAL_RE.search(text):
        return ("No puedo consultar ni mostrar datos personales por este canal. "
                "Si eres estudiante, escribe 2 y valida tu identidad; para un caso "
                "concreto te derivo a Secretaría.")
    return None


def log_event(conn, s: dict, intencion: str, resultado: str, texto: str = "") -> None:
    safe = re.sub(r"(?<!\d)\d{8}(?!\d)", lambda m: hash_dni(m.group(0)), texto)
    log_query(conn, s["id"], s["perfil"], intencion, safe[:200], resultado)


def postulante(conn, s: dict, txt: str) -> Reply:
    d, paso = s["datos"], s["datos"].get("paso")
    if paso == "nombre":
        if len(txt) < 3:
            return Reply("Escribe tu nombre completo (mínimo 3 caracteres).")
        d.update(nombre=txt, paso="dni")
        return Reply(f"Gracias, {txt.split()[0]}. ¿Cuál es tu DNI? (8 dígitos)")
    if paso == "dni":
        if not re.fullmatch(r"\d{8}", txt):
            return Reply("El DNI debe tener exactamente 8 dígitos. Inténtalo otra vez.")
        d.update(dni=txt, paso="telefono")
        log_event(conn, s, "dni_postulante", "capturado", hash_dni(txt))
        return Reply("¿Cuál es tu celular? (9 dígitos, empieza en 9)")
    if paso == "telefono":
        if not re.fullmatch(r"9\d{8}", txt):
            return Reply("El celular debe tener 9 dígitos y empezar en 9. Inténtalo otra vez.")
        d.update(telefono=txt, paso="carrera")
        return Reply("¿Qué carrera te interesa?\n1. Diseño Publicitario\n"
                     "2. Diseño de Modas\n3. Diseño de Interiores\n"
                     "4. Comunicación Audiovisual\n\nResponde con el número o el nombre.")
    carrera = CARRERAS[int(txt) - 1] if txt in {"1", "2", "3", "4"} else txt.strip()
    if len(carrera) < 4:
        return Reply("Indica la carrera que te interesa: 1 a 4, o su nombre.")
    lead_id = create_lead(conn, d["dni"], d["nombre"], d["telefono"], carrera)
    log_event(conn, s, "postulante", f"lead:{lead_id}")
    from .menus import POSTULANTE  # local: menus importa flows (evita el ciclo)
    s.update(estado="postulante_menu", datos={})
    return Reply(f"¡Listo! Registramos tu interés en {carrera}.\n"
                 "Un asesor de Admisión te contactará.\n\n" + POSTULANTE)


def student_dni(conn, repo: StudentRepository, settings: Settings,
                s: dict, txt: str, now: datetime) -> Reply:
    if not re.fullmatch(r"\d{8}", txt):
        return Reply("El DNI debe tener 8 dígitos. Inténtalo otra vez.")
    log_event(conn, s, "dni_estudiante", "consultado", hash_dni(txt))
    alumno = repo.find_by_dni(txt)
    if alumno is None:
        s["datos"]["intentos"] = s["datos"].get("intentos", 0) + 1
        if s["datos"]["intentos"] >= 2:
            return derive(conn, s, "Secretaría", now)
        return Reply("No encontramos ese DNI. Verifícalo y escríbelo otra vez, "
                     "o escribe *asesor*.")
    s["datos"].update(alumno=alumno, intentos=0)
    if settings.identity_mode == "dni_only":
        log_event(conn, s, "acceso_estudiante", "advertencia:dni_only_sin_segundo_factor")
        return student_ok(conn, s, "Acceso solo con DNI (modo de prueba).")
    s["estado"] = "estudiante_segundo_factor"
    return Reply(f"Hola, {alumno['nombres'].split()[0]}. Para validar tu identidad, "
                 "escribe los 4 dígitos de tu fecha de nacimiento (DDMM).")


def second_factor(conn, s: dict, txt: str, now: datetime) -> Reply:
    alumno = s["datos"]["alumno"]
    esperado = datetime.strptime(alumno["fecha_nacimiento"], "%Y-%m-%d").strftime("%d%m")
    if re.fullmatch(r"\d{4}", txt) and txt == esperado:
        log_event(conn, s, "segundo_factor", "ok")
        return student_ok(conn, s)
    s["datos"]["intentos"] += 1
    log_event(conn, s, "segundo_factor", "fallido")
    if s["datos"]["intentos"] >= 2:
        return derive(conn, s, "Secretaría", now)
    return Reply("El dato no coincide. Te queda 1 intento; si falla, "
                 "te derivamos a Secretaría.")


def student_ok(conn, s: dict, nota: str = "") -> Reply:
    from .menus import EGRESADO, ESTUDIANTE  # local: evita el ciclo de import
    a = s["datos"]["alumno"]
    egresado = a["estado"] == "egresado"
    s.update(estado="egresado_menu" if egresado else "estudiante_menu",
             perfil="estudiante", fallos=0)
    log_event(conn, s, "acceso_estudiante", "ok")
    extra = f"\nNota: {nota}" if nota else ""
    return Reply(f"{a['nombres']} — {a['carrera']}, ciclo {a['ciclo']}, "
                 f"estado {a['estado']}.{extra}\n\n"
                 + (EGRESADO if egresado else ESTUDIANTE))


def derive(conn, s: dict, area: str, now: datetime) -> Reply:
    s.update(estado="humano")
    s["datos"]["esperando_area"] = False
    if is_office_hours(now):
        log_event(conn, s, f"derivacion:{area}", "dentro_de_horario")
        return Reply(f"Te derivamos a {area}. Escríbenos a admision@idc.edu.pe y te "
                     "atendemos en horario de oficina (L-V 08:00-13:00 y 17:00-21:30).",
                     source="human")
    ticket = create_ticket(conn, s["id"], area, f"Derivación a {area}", now)
    log_event(conn, s, f"derivacion:{area}", f"ticket:{ticket}")
    return Reply(f"Estamos fuera del horario de atención. Registramos tu solicitud "
                 f"para {area} y te contactamos el siguiente día hábil.",
                 source="human")
