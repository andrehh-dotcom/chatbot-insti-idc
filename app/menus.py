"""Submenús por perfil: textos exactos y resolución de opciones."""
from __future__ import annotations

from .flows import OPCIONES, Reply, derive, log_event

POSTULANTE = (
    "¿Qué quieres saber ahora?\n"
    "1. Carreras y planes de estudio\n"
    "2. Proceso de admisión\n"
    "3. Costos y formas de pago\n"
    "4. Hablar con un asesor\n"
    "5. Volver al menú principal")
ESTUDIANTE = (
    "¿Qué necesitas?\n"
    "1. Matrícula y cronograma\n"
    "2. Trámites y convalidaciones\n"
    "3. Q10 y aulas\n"
    "4. Pagos y cuentas\n"
    "5. Hablar con Secretaría\n"
    "6. Volver al menú principal")
EGRESADO = (
    "Egresado IDC:\n"
    "1. Trámite de titulación\n"
    "2. Bolsa de trabajo\n"
    "3. Contacto con coordinación\n"
    "4. Volver al menú principal")
TITULACION = (
    "Trámite de titulación:\n"
    "1. Requisitos\n"
    "2. Costos\n"
    "3. Entrega de carpetas\n"
    "4. Volver")
INFO = (
    "Información general:\n"
    "1. Ubicación y sede\n"
    "2. Horarios de atención\n"
    "3. Canales oficiales\n"
    "4. Carreras y duración\n"
    "5. Volver al menú principal")

MENUS = {
    "postulante_menu": POSTULANTE,
    "estudiante_menu": ESTUDIANTE,
    "egresado_menu": EGRESADO,
    "egresado_titulacion": TITULACION,
    "info_menu": INFO,
}

KB_OPTIONS = {
    "postulante_menu": {"1": "carreras", "2": "admision", "3": "costos"},
    "estudiante_menu": {"1": "matricula", "2": "tramites", "3": "q10",
                        "4": "pagos"},
    "egresado_menu": {"2": "bolsa"},
    "info_menu": {"1": "ubicacion", "2": "horarios", "3": "canales",
                  "4": "carreras"},
}
AREAS = {
    "postulante_menu": {"4": "Admisión"},
    "estudiante_menu": {"5": "Secretaría"},
    "egresado_menu": {"3": "Coordinación"},
}
BACK = {
    "postulante_menu": "5",
    "estudiante_menu": "6",
    "egresado_menu": "4",
    "egresado_titulacion": "4",
    "info_menu": "5",
}
PENDIENTES = {
    "1": ("Requisitos: certificado de estudios de 6 semestres, constancia de egresado "
          "y no adeudar, acreditación de EFSRT e idioma extranjero y comprobante de "
          "pago. Modalidades (RVM 049-2021-MINEDU): Examen de Suficiencia Profesional "
          "o Proyecto de Aplicación."),
    "2": ("Costos TUPA 2026: derecho de titulación S/ 450.00, constancia de título en "
          "trámite S/ 30.00 y duplicado de título S/ 500.00."),
    "3": ("La recepción de expedientes está vigente todo el año según el cronograma de "
          "jurados de cada carrera. Plazo de emisión [PENDIENTE: días hábiles]. "
          "Derivación: academicasecretaria2@gmail.com."),
}


def text(state: str) -> str:
    """Texto del menú del estado; OPCIONES si el estado no tiene submenú."""
    return MENUS.get(state, OPCIONES)


def _main(s: dict) -> Reply:
    s["estado"] = "menu"
    return Reply("Menú principal:\n" + OPCIONES, source="menu")


def _kb(conn, s: dict, state: str, low: str, kb, entry_id: str) -> Reply:
    entry = kb.get(entry_id)
    if entry is None:
        return Reply("PENDIENTE: información no disponible.", source="kb")
    log_event(conn, s, f"menu:{state}:{low}", "resuelto")
    return Reply(entry["respuesta"], source="kb")


def handle(state: str, low: str, conn, s: dict, now, kb) -> Reply | None:
    """Resuelve la opción; None si el texto no es una opción de este menú."""
    if state == "egresado_menu" and low in {"1", "titulacion", "titulo"}:
        s["estado"] = "egresado_titulacion"
        return Reply(TITULACION, source="menu")
    if state == "egresado_titulacion" and low in PENDIENTES:
        log_event(conn, s, f"menu:{state}:{low}", "resuelto")
        return Reply(PENDIENTES[low], source="kb")
    if low in {BACK.get(state), "volver"}:
        if state == "egresado_titulacion":
            s["estado"] = "egresado_menu"
            return Reply(EGRESADO, source="menu")
        return _main(s)
    area = AREAS.get(state, {}).get(low)
    if area:
        return derive(conn, s, area, now)
    entry_id = KB_OPTIONS.get(state, {}).get(low)
    if entry_id:
        return _kb(conn, s, state, low, kb, entry_id)
    return None
