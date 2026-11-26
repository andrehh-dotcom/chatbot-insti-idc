"""Adaptador MySQL -> interfaz sqlite3 usada por ``app.db``.

Permite que el resto del chatbot no cambie: expone execute()/executescript()/
commit()/close() y devuelve filas tipo dict (compatibles con ``row["clave"]``
y ``dict(row)``). Cada hilo usa su propia conexion real (thread-local), asi
FastAPI no comparte una conexion MySQL entre peticiones.

Uso local unicamente. Para produccion, sustituir por un pool de conexiones.
"""
from __future__ import annotations

import threading
from urllib.parse import unquote, urlparse

import pymysql
from pymysql.cursors import DictCursor


def _translate(sql: str) -> str:
    """Convierte los marcadores '?' de SQLite a '%s' de PyMySQL, fuera de comillas."""
    out: list[str] = []
    quote: str | None = None
    i = 0
    while i < len(sql):
        ch = sql[i]
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < len(sql):
                out.append(sql[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ("'", '"', "`"):
            quote = ch
            out.append(ch)
        elif ch == "?":
            out.append("%s")
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _statements(script: str) -> list[str]:
    """Separa un .sql en sentencias, ignorando comentarios -- y ; dentro de comillas."""
    lines = [line for line in script.splitlines()
             if not line.lstrip().startswith("--")]
    clean = "\n".join(lines)
    result: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    for ch in clean:
        if quote:
            buf.append(ch)
            if ch == "\\" :
                continue
            if ch == quote:
                quote = None
        elif ch in ("'", '"', "`"):
            quote = ch
            buf.append(ch)
        elif ch == ";":
            stmt = "".join(buf).strip()
            if stmt:
                result.append(stmt)
            buf = []
        else:
            buf.append(ch)
    stmt = "".join(buf).strip()
    if stmt:
        result.append(stmt)
    return result


class _Cursor:
    """Envoltorio minimo para parecerse al cursor de sqlite3."""

    def __init__(self, cursor, lock: threading.RLock):
        self._cursor = cursor
        self._lock = lock

    def fetchone(self):
        with self._lock:
            return self._cursor.fetchone()

    def fetchall(self):
        with self._lock:
            return self._cursor.fetchall()

    def __iter__(self):
        with self._lock:
            return iter(self._cursor.fetchall())

    @property
    def lastrowid(self) -> int:
        return self._cursor.lastrowid or 0

    @property
    def rowcount(self) -> int:
        return self._cursor.rowcount

    def close(self) -> None:
        self._cursor.close()


class MySQLConnection:
    """Conexion MySQL con API compatible con el subconjunto de sqlite3 usado."""

    backend = "mysql"

    def __init__(self, host: str = "localhost", port: int = 3306,
                 user: str = "root", password: str = "",
                 database: str = "idc_chatbot", charset: str = "utf8mb4"):
        self._params = dict(host=host, port=int(port), user=user,
                            password=password, database=database,
                            charset=charset, cursorclass=DictCursor,
                            autocommit=False)
        self._local = threading.local()
        self._lock = threading.RLock()

    def _real(self):
        conn = getattr(self._local, "conn", None)
        if conn is None or not conn.open:
            conn = pymysql.connect(**self._params)
            self._local.conn = conn
        return conn

    def execute(self, sql: str, params=()) -> _Cursor:
        with self._lock:
            cursor = self._real().cursor()
            cursor.execute(_translate(sql), params)
            return _Cursor(cursor, self._lock)

    def executemany(self, sql: str, seq_of_params) -> _Cursor:
        with self._lock:
            cursor = self._real().cursor()
            cursor.executemany(_translate(sql), seq_of_params)
            return _Cursor(cursor, self._lock)

    def executescript(self, script: str) -> None:
        with self._lock:
            conn = self._real()
            for statement in _statements(script):
                cursor = conn.cursor()
                try:
                    cursor.execute(statement)
                finally:
                    cursor.close()

    def commit(self) -> None:
        with self._lock:
            self._real().commit()

    def rollback(self) -> None:
        with self._lock:
            self._real().rollback()

    def close(self) -> None:
        conn = getattr(self._local, "conn", None)
        if conn is not None and conn.open:
            conn.close()
        self._local.conn = None


def connect_dsn(dsn: str) -> MySQLConnection:
    """Construye una conexion desde mysql://usuario:clave@host:3306/base."""
    parsed = urlparse(dsn)
    if parsed.scheme not in ("mysql", "pymysql"):
        raise ValueError(f"DSN MySQL invalido: {dsn}")
    return MySQLConnection(
        host=parsed.hostname or "localhost",
        port=parsed.port or 3306,
        user=unquote(parsed.username or "root"),
        password=unquote(parsed.password or ""),
        database=(parsed.path or "").lstrip("/") or "idc_chatbot",
    )
