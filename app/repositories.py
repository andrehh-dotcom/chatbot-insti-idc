"""Fuentes de datos de estudiantes: SQLite local o BD institucional (stub)."""
from __future__ import annotations

import os
import sqlite3
from abc import ABC, abstractmethod

from . import db
from .config import Settings


class StudentRepository(ABC):
    @abstractmethod
    def find_by_dni(self, dni: str) -> dict | None:
        """Devuelve el estudiante o None."""


class SqliteStudentRepository(StudentRepository):
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def find_by_dni(self, dni: str) -> dict | None:
        return db.get_student(self.conn, dni)


class ExternalStudentRepository(StudentRepository):
    """Stub de la BD institucional (Q10).

    Mapeo esperado de la fuente externa al dict interno:
      dni              -> documento de identidad, 8 dígitos, sin espacios
      nombres          -> nombres y apellidos completos
      carrera          -> nombre de la carrera tal como figura en IDC
      ciclo            -> ciclo académico actual (entero)
      estado           -> activo | egresado | inactivo
      fecha_nacimiento -> ISO YYYY-MM-DD (segundo factor DDMM)

    Implementación pendiente: leer EXTERNAL_DB_DSN, abrir la conexión y
    consultar por DNI. No se debe cachear ni registrar el DNI en claro.
    """

    def __init__(self, dsn: str = ""):
        self.dsn = dsn or os.environ.get("EXTERNAL_DB_DSN", "")

    def find_by_dni(self, dni: str) -> dict | None:
        raise NotImplementedError("PENDIENTE: acceso a BD institucional (Q10)")


def build_student_repository(conn: sqlite3.Connection, settings: Settings) -> StudentRepository:
    if settings.student_source == "external":
        return ExternalStudentRepository(settings.external_db_dsn)
    return SqliteStudentRepository(conn)
