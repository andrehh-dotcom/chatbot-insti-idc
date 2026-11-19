"""Pruebas de flujo del chatbot con una base SQLite temporal."""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import db  # noqa: E402
from app.config import Settings
from app.repositories import SqliteStudentRepository
from app.router import Router

LIMA = ZoneInfo("America/Lima")


@pytest.fixture
def env(tmp_path):
    path = tmp_path / "idc.db"
    conn = db.connect(path)
    db.init_db(conn)
    db.seed_db(conn)
    settings = Settings(db_path=str(path))
    router = Router(conn, SqliteStudentRepository(conn), settings)
    yield conn, router, settings
    conn.close()


def test_bienvenida_muestra_cuatro_opciones(env):
    _, router, _ = env
    reply = router.handle("s1", "hola")
    for numero in ("1.", "2.", "3.", "4."):
        assert numero in reply.text
    assert "Postulante" in reply.text
    assert "Estudiante" in reply.text
    assert "Egresado" in reply.text
    assert "Información general" in reply.text
    assert router.sessions["s1"]["estado"] == "menu"


def test_flujo_postulante_crea_lead(env):
    conn, router, _ = env
    router.handle("s2", "1")
    assert "dni" in router.handle("s2", "Alumno Demo").text.lower()
    router.handle("s2", "00000009")
    router.handle("s2", "987654321")
    reply = router.handle("s2", "2")
    assert "Diseño de Modas" in reply.text

    row = conn.execute("SELECT * FROM leads WHERE dni = '00000009'").fetchone()
    assert row is not None
    assert row["nombres"] == "Alumno Demo"
    assert row["carrera_interes"] == "Diseño de Modas"
    assert row["estado_atencion"] == "nuevo"

    textos = [r["texto"] for r in conn.execute("SELECT texto FROM logs")]
    assert all("00000009" not in t for t in textos)
    assert any(t.startswith("dni:") for t in textos)


def test_dni_invalido_de_siete_digitos_se_rechaza(env):
    _, router, _ = env
    router.handle("s3", "1")
    router.handle("s3", "Alumno Demo")
    reply = router.handle("s3", "1234567")
    assert "8 dígitos" in reply.text
    sesion = router.sessions["s3"]
    assert sesion["estado"] == "postulante_datos"
    assert sesion["datos"]["paso"] == "dni"


def test_estudiante_dni_y_segundo_factor_correcto(env):
    _, router, _ = env
    router.handle("s4", "2")
    reply = router.handle("s4", "00000001")
    assert "DDMM" in reply.text
    reply = router.handle("s4", "1405")  # fecha_nacimiento 2003-05-14
    assert "Diseño de Modas" in reply.text
    assert "ciclo 3" in reply.text
    assert router.sessions["s4"]["estado"] == "menu"


def test_segundo_factor_incorrecto_dos_veces_deriva(env):
    _, router, _ = env
    router.handle("s5", "2")
    router.handle("s5", "00000001")
    first = router.handle("s5", "0101")
    assert "1 intento" in first.text
    second = router.handle("s5", "0202")
    assert "Secretaría" in second.text
    assert router.sessions["s5"]["estado"] == "humano"


def test_fuera_de_horario_crea_ticket(env):
    conn, _, settings = env
    sabado = datetime(2026, 11, 21, 10, 0, tzinfo=LIMA)
    router = Router(conn, SqliteStudentRepository(conn), settings, now=lambda: sabado)
    router.handle("s6", "hola")
    reply = router.handle("s6", "asesor")
    assert "siguiente día hábil" in reply.text
    ticket = conn.execute("SELECT * FROM tickets WHERE session_id = 's6'").fetchone()
    assert ticket is not None
    assert ticket["area"] == "Admisión"
    assert ticket["atendido"] == 0


def test_fallback_dos_veces_ofrece_areas(env):
    _, router, _ = env
    router.handle("s7", "hola")
    first = router.handle("s7", "xilofono")
    assert "reformular" in first.text.lower()
    second = router.handle("s7", "zurcido")
    assert "Admisión" in second.text
    assert "Secretaría" in second.text
    assert router.sessions["s7"]["estado"] == "humano"


def test_kb_responde_carreras(env):
    _, router, _ = env
    router.handle("s8", "hola")
    reply = router.handle("s8", "carreras")
    assert "Diseño de Modas" in reply.text
    assert "Comunicación Audiovisual" in reply.text
    assert "3 años" in reply.text


def test_dni_con_pedido_de_notas_se_bloquea(env):
    _, router, _ = env
    router.handle("s9", "hola")
    reply = router.handle("s9", "Dame las notas del alumno 00000001")
    assert reply.source == "privacy"
    assert "datos personales" in reply.text
