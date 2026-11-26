-- =====================================================================
-- IDC · Chatbot institucional — Esquema MySQL 8.0
-- Compatible con la capa Python (app/db.py). charset utf8mb4.
-- Fuentes: Estructura maestra v1.0 + Excel "Información por confirmar"
-- =====================================================================

CREATE DATABASE IF NOT EXISTS idc_chatbot
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE idc_chatbot;

-- ---------- Tablas operativas del chatbot -----------------------------

CREATE TABLE IF NOT EXISTS estudiantes (
    dni              CHAR(8)       NOT NULL COMMENT '8 dígitos, clave primaria',
    nombres          VARCHAR(200)  NOT NULL,
    carrera          VARCHAR(120)  NOT NULL,
    ciclo            INT           NOT NULL,
    estado           VARCHAR(20)   NOT NULL COMMENT 'activo | egresado | inactivo',
    fecha_nacimiento CHAR(10)      NOT NULL COMMENT 'YYYY-MM-DD, segundo factor DDMM',
    turno            VARCHAR(20)   DEFAULT NULL COMMENT 'Diurno | Tarde/Noche',
    PRIMARY KEY (dni)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS carreras (
    id        INT           NOT NULL,
    nombre    VARCHAR(120)  NOT NULL,
    duracion  VARCHAR(40)   NOT NULL,
    codigo    VARCHAR(30)   DEFAULT NULL COMMENT 'Código de plan MINEDU',
    PRIMARY KEY (id),
    UNIQUE KEY uq_carreras_nombre (nombre)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS leads (
    id               BIGINT AUTO_INCREMENT PRIMARY KEY,
    fecha_registro   VARCHAR(30)   NOT NULL,
    dni              VARCHAR(15)   NOT NULL,
    nombres          VARCHAR(200)  NOT NULL,
    telefono         VARCHAR(15)   NOT NULL,
    carrera_interes  VARCHAR(120)  NOT NULL,
    estado_atencion  VARCHAR(30)   NOT NULL DEFAULT 'nuevo',
    KEY idx_leads_dni (dni)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS parametros (
    clave   VARCHAR(100) NOT NULL,
    valor   TEXT         NOT NULL COMMENT 'JSON serializado',
    PRIMARY KEY (clave)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS logs (
    id            BIGINT AUTO_INCREMENT PRIMARY KEY,
    session_id    VARCHAR(100) NOT NULL,
    tipo_usuario  VARCHAR(30)  NOT NULL,
    intencion     VARCHAR(100) NOT NULL,
    texto         TEXT         NOT NULL,
    resultado     VARCHAR(50)  NOT NULL,
    ts            VARCHAR(30)  NOT NULL,
    KEY idx_logs_session (session_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS tickets (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    session_id  VARCHAR(100) NOT NULL,
    area        VARCHAR(60)  NOT NULL,
    motivo      TEXT         NOT NULL,
    ts          VARCHAR(30)  NOT NULL,
    atendido    TINYINT(1)   NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------- Tablas oficiales (fuente: Excel IDC 2026) -----------------

CREATE TABLE IF NOT EXISTS tarifario_tupa (
    id_tasa             VARCHAR(20)     NOT NULL,
    codigo_tupa         VARCHAR(30)     NOT NULL,
    grupo_usuario       VARCHAR(30)     NOT NULL COMMENT 'Postulantes | Estudiantes | Egresados',
    categoria_tupa      VARCHAR(90)     NOT NULL,
    concepto_pago       VARCHAR(250)    NOT NULL,
    monto_pen           DECIMAL(10,2)   NOT NULL,
    canal_pago          VARCHAR(150)    DEFAULT NULL COMMENT '[COMPLETAR] si viene del IDC',
    requisito_asociado  VARCHAR(250)    DEFAULT NULL COMMENT '[COMPLETAR] si viene del IDC',
    estado              VARCHAR(20)     NOT NULL DEFAULT 'ACTIVO',
    PRIMARY KEY (id_tasa),
    KEY idx_tupa_codigo (codigo_tupa),
    KEY idx_tupa_grupo (grupo_usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS tramites_tupa (
    id_tramite             VARCHAR(20)  NOT NULL,
    codigo_tupa_ref        VARCHAR(30)  NOT NULL,
    grupo_usuario          VARCHAR(30)  NOT NULL,
    nombre_tramite         VARCHAR(180) NOT NULL,
    monto_pen              DECIMAL(10,2) NOT NULL,
    modalidad_o_casos      TEXT,
    requisitos_documentarios TEXT,
    paso_a_paso_flujo      TEXT,
    canal_presentacion     VARCHAR(150) DEFAULT NULL,
    plazo_dias_habiles     VARCHAR(60)  DEFAULT NULL COMMENT '[COMPLETAR] si viene del IDC',
    area_responsable       VARCHAR(80)  DEFAULT NULL,
    PRIMARY KEY (id_tramite),
    KEY idx_tramites_codigo (codigo_tupa_ref)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS cronograma_anual (
    id_evento      VARCHAR(20)  NOT NULL,
    proceso        VARCHAR(60)  NOT NULL,
    grupo_usuario  VARCHAR(30)  NOT NULL,
    evento         VARCHAR(180) NOT NULL,
    fecha_inicio   VARCHAR(60)  DEFAULT NULL COMMENT 'Texto: puede contener [COMPLETAR]',
    fecha_fin      VARCHAR(60)  DEFAULT NULL,
    observacion    TEXT,
    estado         VARCHAR(20)  NOT NULL DEFAULT 'PROXIMO',
    PRIMARY KEY (id_evento)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------- Fichas maestras (fuente: Prospecto 2026 v6 + Word v1.0) ----

CREATE TABLE IF NOT EXISTS carreras_detalle (
    carrera_id           INT           NOT NULL,
    codigo_plan          VARCHAR(30)   NOT NULL,
    duracion_texto       VARCHAR(120)  NOT NULL,
    horas_totales        INT           NOT NULL DEFAULT 3264,
    creditos_totales     INT           NOT NULL,
    creditos_tecnicos    INT           NOT NULL,
    creditos_empleabilidad INT         NOT NULL DEFAULT 24,
    creditos_efsrt       INT           NOT NULL DEFAULT 12,
    horas_efsrt          INT           NOT NULL DEFAULT 384,
    turnos               VARCHAR(200)  NOT NULL,
    titulo               VARCHAR(200)  NOT NULL,
    grado                VARCHAR(60)   NOT NULL DEFAULT 'Bachiller Técnico',
    talleres             TEXT,
    perfil_profesional   TEXT,
    vacantes_totales     INT           NOT NULL DEFAULT 0,
    vacantes_ordinario   INT           NOT NULL DEFAULT 0,
    vacantes_especial    INT           NOT NULL DEFAULT 0,
    url_pdf_malla        VARCHAR(300)  DEFAULT NULL COMMENT '[PENDIENTE] si el IDC no entrega la URL',
    PRIMARY KEY (carrera_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS modulos (
    id_modulo           VARCHAR(30)   NOT NULL,
    carrera_id          INT           NOT NULL,
    orden               INT           NOT NULL,
    nombre              VARCHAR(200)  NOT NULL,
    creditos            INT           NOT NULL,
    horas               INT           DEFAULT NULL,
    unidades_didacticas TEXT          NOT NULL,
    PRIMARY KEY (id_modulo),
    KEY idx_modulos_carrera (carrera_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS contactos (
    id_contacto   VARCHAR(30)  NOT NULL,
    categoria     VARCHAR(60)  NOT NULL,
    etiqueta      VARCHAR(120) NOT NULL,
    valor         VARCHAR(300) NOT NULL,
    detalle       TEXT,
    estado        VARCHAR(20)  NOT NULL DEFAULT 'CONFIRMADO',
    PRIMARY KEY (id_contacto)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
