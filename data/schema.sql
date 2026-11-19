-- Esquema local del chatbot IDC. Sin ORM/migraciones: se aplica al arrancar.
CREATE TABLE IF NOT EXISTS estudiantes (
    dni              TEXT PRIMARY KEY,
    nombres          TEXT NOT NULL,
    carrera          TEXT NOT NULL,
    ciclo            INTEGER NOT NULL,
    estado           TEXT NOT NULL,
    fecha_nacimiento TEXT NOT NULL   -- ISO YYYY-MM-DD, solo para segundo factor
);

CREATE TABLE IF NOT EXISTS carreras (
    id       INTEGER PRIMARY KEY,
    nombre   TEXT NOT NULL UNIQUE,
    duracion TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS leads (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_registro   TEXT NOT NULL,
    dni              TEXT NOT NULL,
    nombres          TEXT NOT NULL,
    telefono         TEXT NOT NULL,
    carrera_interes  TEXT NOT NULL,
    estado_atencion  TEXT NOT NULL DEFAULT 'nuevo'
);

CREATE TABLE IF NOT EXISTS parametros (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL             -- JSON serializado
);

CREATE TABLE IF NOT EXISTS logs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id   TEXT NOT NULL,
    tipo_usuario TEXT NOT NULL,
    intencion    TEXT NOT NULL,
    texto        TEXT NOT NULL,
    resultado    TEXT NOT NULL,
    ts           TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tickets (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    area       TEXT NOT NULL,
    motivo     TEXT NOT NULL,
    ts         TEXT NOT NULL,
    atendido   INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_logs_session ON logs(session_id);
CREATE INDEX IF NOT EXISTS idx_leads_dni ON leads(dni);
