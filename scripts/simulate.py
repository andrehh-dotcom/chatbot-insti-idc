#!/usr/bin/env python3
"""Simulador local del chatbot IDC, sin FastAPI ni red."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db  # noqa: E402
from app.config import load_settings  # noqa: E402
from app.repositories import build_student_repository  # noqa: E402
from app.router import Router  # noqa: E402

SCRIPT = [
    "hola",
    "4", "2", "5",                                   # info general: horarios y volver
    "1", "Alumno Demo", "00000009", "987654321", "2",  # postulante y lead
    "1", "5",                                        # carreras y volver
    "2", "00000001", "1405",                         # estudiante validado
    "4", "6",                                        # pagos y volver
    "3", "1", "1", "4", "4",                         # egresado: titulación y volver
    "asesor",                                        # derivación
]


def show(turn: str, reply) -> None:
    print(f"Tú:  {turn}")
    print(f"Bot: {reply.text}")
    if reply.buttons:
        print(f"     [botones: {', '.join(reply.buttons)}]")
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulador del chatbot IDC")
    parser.add_argument("--script", action="store_true",
                        help="reproduce una conversación fija y termina")
    parser.add_argument("--session", default="demo-local",
                        help="identificador de sesión (por defecto demo-local)")
    args = parser.parse_args()

    settings = load_settings()
    path = ":memory:" if args.script else settings.db_path
    conn = db.connect(path)
    db.init_db(conn)
    db.seed_db(conn)
    router = Router(conn, build_student_repository(conn, settings), settings)

    print("=== Chatbot IDC — simulador local ===")
    print(f"Modo WhatsApp: {settings.mode} | Identidad: {settings.identity_mode}\n")

    if args.script:
        for turn in SCRIPT:
            show(turn, router.handle(args.session, turn))
        return 0

    print("Escribe 'salir' para terminar.\n")
    while True:
        try:
            turn = input("Tú:  ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if turn.strip().lower() in {"salir", "exit", "quit"}:
            break
        show(turn, router.handle(args.session, turn))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
