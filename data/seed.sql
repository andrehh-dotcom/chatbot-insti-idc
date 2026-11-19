-- Datos DEMO falsos. Prohibido cargar información real de estudiantes.
-- Idempotente: se ejecuta en cada arranque con INSERT OR IGNORE.
INSERT OR IGNORE INTO estudiantes (dni, nombres, carrera, ciclo, estado, fecha_nacimiento) VALUES
    ('00000001', 'Alumno Demo Uno',    'Diseño de Modas',          3, 'activo',   '2003-05-14'),
    ('00000002', 'Alumno Demo Dos',    'Diseño Publicitario',      5, 'activo',   '2002-11-02'),
    ('00000003', 'Alumno Demo Tres',   'Comunicación Audiovisual', 1, 'activo',   '2004-01-30'),
    ('00000004', 'Egresada Demo Cuatro', 'Diseño de Interiores',   6, 'egresado', '2000-07-19'),
    ('00000005', 'Alumno Demo Cinco',  'Diseño de Modas',          4, 'activo',   '2001-12-05'),
    ('00000006', 'Alumno Demo Seis',   'Diseño Publicitario',      2, 'inactivo', '2005-03-22');

INSERT OR IGNORE INTO carreras (id, nombre, duracion) VALUES
    (1, 'Diseño Publicitario',     '3 años'),
    (2, 'Diseño de Modas',         '3 años'),
    (3, 'Diseño de Interiores',    '3 años'),
    (4, 'Comunicación Audiovisual', '3 años');

INSERT OR IGNORE INTO parametros (clave, valor) VALUES
    ('cronograma',    '{"estado": "PENDIENTE-IDC", "detalle": "Fechas oficiales del cronograma de admisión"}'),
    ('tarifario',     '{"estado": "PENDIENTE-IDC", "detalle": "Tarifario oficial de pensiones y matrícula"}'),
    ('tramites_tupa', '{"estado": "PENDIENTE-IDC", "detalle": "Procedimientos y costos TUPA"}');
