"""Acceso a SQLite con la stdlib: conexión, esquema, seed y consultas."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LIMA = ZoneInfo("America/Lima")


def _now() -> str:
    return datetime.now(LIMA).isoformat(timespec="seconds")


def connect(path: str | Path) -> sqlite3.Connection:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript((DATA_DIR / "schema.sql").read_text(encoding="utf-8"))
    conn.commit()


def seed_db(conn: sqlite3.Connection) -> None:
    """Carga datos demo solo si la tabla de estudiantes está vacía."""
    total = conn.execute("SELECT COUNT(*) FROM estudiantes").fetchone()[0]
    if total == 0:
        conn.executescript((DATA_DIR / "seed.sql").read_text(encoding="utf-8"))
        conn.commit()


def get_student(conn: sqlite3.Connection, dni: str) -> dict | None:
    row = conn.execute("SELECT * FROM estudiantes WHERE dni = ?", (dni,)).fetchone()
    return dict(row) if row else None


def create_lead(conn: sqlite3.Connection, dni: str, nombres: str,
                telefono: str, carrera: str) -> int:
    cur = conn.execute(
        """INSERT INTO leads (fecha_registro, dni, nombres, telefono,
           carrera_interes, estado_atencion) VALUES (?, ?, ?, ?, ?, ?)""",
        (_now(), dni, nombres, telefono, carrera, "nuevo"),
    )
    conn.commit()
    return int(cur.lastrowid)


def create_ticket(conn: sqlite3.Connection, session_id: str, area: str,
                  motivo: str, when: datetime | None = None) -> int:
    ts = (when or datetime.now(LIMA)).isoformat(timespec="seconds")
    cur = conn.execute(
        "INSERT INTO tickets (session_id, area, motivo, ts, atendido) VALUES (?, ?, ?, ?, 0)",
        (session_id, area, motivo, ts),
    )
    conn.commit()
    return int(cur.lastrowid)


def log_query(conn: sqlite3.Connection, session_id: str, tipo_usuario: str,
              intencion: str, texto: str, resultado: str) -> None:
    conn.execute(
        """INSERT INTO logs (session_id, tipo_usuario, intencion, texto, resultado, ts)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (session_id, tipo_usuario, intencion, texto, resultado, _now()),
    )
    conn.commit()


def get_param(conn: sqlite3.Connection, clave: str):
    row = conn.execute("SELECT valor FROM parametros WHERE clave = ?", (clave,)).fetchone()
    if row is None:
        return None
    try:
        return json.loads(row["valor"])
    except (TypeError, json.JSONDecodeError):
        return row["valor"]


def set_param(conn: sqlite3.Connection, clave: str, valor) -> None:
    texto = valor if isinstance(valor, str) else json.dumps(valor, ensure_ascii=False)
    conn.execute(
        """INSERT INTO parametros (clave, valor) VALUES (?, ?)
           ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor""",
        (clave, texto),
    )
    conn.commit()
