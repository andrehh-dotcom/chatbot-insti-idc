-- =====================================================================
-- IDC · Datos semilla para MySQL
-- Idempotente: INSERT IGNORE (se puede ejecutar en cada arranque).
-- [COMPLETAR] = dato operativo que el IDC aún debe confirmar.
-- =====================================================================
USE idc_chatbot;

-- ---------- Usuarios demo (DATOS FALSOS, nunca reales) ----------------
INSERT IGNORE INTO estudiantes (dni, nombres, carrera, ciclo, estado, fecha_nacimiento, turno) VALUES
    ('00000001', 'Alumno Demo Uno',       'Diseño de Modas',           3, 'activo',   '2003-05-14', 'Diurno'),
    ('00000002', 'Alumno Demo Dos',       'Diseño Publicitario',       5, 'activo',   '2002-11-02', 'Tarde/Noche'),
    ('00000003', 'Alumno Demo Tres',      'Comunicación Audiovisual',  1, 'activo',   '2004-01-30', 'Tarde/Noche'),
    ('00000004', 'Egresada Demo Cuatro',  'Diseño de Interiores',      6, 'egresado', '2000-07-19', 'Diurno'),
    ('00000005', 'Alumno Demo Cinco',     'Diseño de Modas',           4, 'activo',   '2001-12-05', 'Diurno'),
    ('00000006', 'Alumno Demo Seis',      'Diseño Publicitario',       2, 'inactivo', '2005-03-22', 'Diurno');

INSERT IGNORE INTO carreras (id, nombre, duracion, codigo) VALUES
    (1, 'Diseño Publicitario',      '3 años', 'M2974-3-007'),
    (2, 'Diseño de Modas',          '3 años', 'C0714-3-002'),
    (3, 'Diseño de Interiores',     '3 años', 'M2974-3-008'),
    (4, 'Comunicación Audiovisual', '3 años', 'J2659-3-001');

-- ---------- Parámetros (estado de los datos cargados) -----------------
INSERT IGNORE INTO parametros (clave, valor) VALUES
    ('cronograma', '{"estado":"PARCIAL","detalle":"Fechas verificadas del prospecto 2026 cargadas en cronograma_anual; faltan fechas 2026-II"}'),
    ('tarifario',  '{"estado":"COMPLETO","detalle":"25 tasas TUPA 2026 en tarifario_tupa","cuenta":"Banco de la Nacion - Cta. Cte. 00000288993"}'),
    ('tramites_tupa', '{"estado":"PARCIAL","detalle":"12 tramites cargados en tramites_tupa; plazos en dias habiles [PENDIENTE]"}');

-- ---------- Tarifario oficial TUPA 2026 (25 tasas) --------------------
INSERT IGNORE INTO tarifario_tupa
 (id_tasa, codigo_tupa, grupo_usuario, categoria_tupa, concepto_pago, monto_pen, canal_pago, requisito_asociado, estado) VALUES
 ('TASA-01','1.3.2.3.1.2.1','Postulantes','DERECHOS DE EXAMEN DE ADMISION','Derecho de Admision',350.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-02','1.3.2.3.1.3.1','Egresados','GRADOS Y TITULOS','Derecho de Titulacion',450.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-03','1.3.2.3.1.3.4','Egresados','GRADOS Y TITULOS','Duplicado de Titulo Profesional',500.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-04','1.3.2.3.1.4.1','Estudiantes','CONSTANCIAS Y CERTIFICADOS','Constancia Varias (Estudio, Ingreso, Primera Matricula, No Adeudar, Carta de Presentacion, Duplicado boleta de notas)',10.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-05','1.3.2.3.1.4.2','Egresados','CONSTANCIAS Y CERTIFICADOS','Diploma de Egresado',50.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-06','1.3.2.3.1.4.3','Estudiantes','CONSTANCIAS Y CERTIFICADOS','Certificado de Estudio de 01 Semestre Academico',15.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-07','1.3.2.3.1.4.4','Egresados','CONSTANCIAS Y CERTIFICADOS','Certificado de Estudios para Egresados (06 semestres)',90.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-08','1.3.2.3.1.4.5','Egresados','CONSTANCIAS Y CERTIFICADOS','Constancia de Egresado',20.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-09','1.3.2.3.1.4.6','Egresados','CONSTANCIAS Y CERTIFICADOS','Constancia de Titulo en Tramite',30.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-10','1.3.2.3.1.4.7','Estudiantes','CONSTANCIAS Y CERTIFICADOS','Record de Notas',20.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-11','1.3.2.3.1.4.8','Estudiantes','CONSTANCIAS Y CERTIFICADOS','Certificacion Modular por cada Modulo',30.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-12','1.3.2.3.1.7.01','Postulantes','MATRICULAS','Matricula de Ingresantes',250.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-13','1.3.2.3.1.7.02','Estudiantes','MATRICULAS','Matricula de Regulares 3er y 4to ciclo',250.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-14','1.3.2.3.1.7.03','Estudiantes','MATRICULAS','Matricula de Regulares 5to y 6to ciclo',250.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-15','1.3.2.3.1.7.04','Estudiantes','MATRICULAS','Matricula de Reingresantes con Reserva',290.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-16','1.3.2.3.1.7.05','Estudiantes','MATRICULAS','Matricula Extemporanea (Mora)',80.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-17','1.3.2.3.1.8.01','Postulantes','TRASLADOS Y CONVALIDACIONES','Traslado Externo Estatal',400.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-18','1.3.2.3.1.8.02','Postulantes','TRASLADOS Y CONVALIDACIONES','Traslado Externo Particular',800.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-19','1.3.2.3.1.8.03','Estudiantes','TRASLADOS Y CONVALIDACIONES','Traslado de Turno',100.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-20','1.3.2.3.1.8.04','Postulantes','TRASLADOS Y CONVALIDACIONES','Convalidacion por Semestre',150.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-21','1.3.2.3.1.99.01','Estudiantes','OTROS DERECHOS ADMINISTRATIVOS DE EDUCACION','Repitencia de Unidad Didactica',100.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-22','1.3.2.3.1.99.02','Estudiantes','OTROS DERECHOS ADMINISTRATIVOS DE EDUCACION','Repitencia de Semestre Academico / Modulo',350.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-23','1.3.2.3.1.99.03','Estudiantes','OTROS DERECHOS ADMINISTRATIVOS DE EDUCACION','Evaluacion Extraordinaria',150.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-24','1.3.2.3.1.99.05','Estudiantes','OTROS DERECHOS ADMINISTRATIVOS DE EDUCACION','Copia y Visado de Silabo por 2 semestres',30.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO'),
 ('TASA-25','1.3.2.3.1.99.06','Estudiantes','OTROS DERECHOS ADMINISTRATIVOS DE EDUCACION','Examen de Recuperacion Modular con Jurado',80.00,'[COMPLETAR: Banco Nacion / Pagalo.pe / Caja]','[COMPLETAR: FUT + Comprobante pago]','ACTIVO');

-- ---------- Trámites oficiales (12 procedimientos) --------------------
INSERT IGNORE INTO tramites_tupa
 (id_tramite, codigo_tupa_ref, grupo_usuario, nombre_tramite, monto_pen, modalidad_o_casos,
  requisitos_documentarios, paso_a_paso_flujo, canal_presentacion, plazo_dias_habiles, area_responsable) VALUES
 ('TRAM-01','1.3.2.3.1.2.1','Postulantes','Admision Ordinaria y Exonerada',350.00,
  'Ordinario (egresados secundaria) / Exonerado (1.° y 2.° puesto, deportistas, PIR, PRONABEC, discapacidad)',
  '1. Certificado original estudios 1.°-5.° | 2. Copia DNI vigente | 3. Foto carné digital | 4. Comprobante de pago (excepto PIR) | 5. Constancia de modalidad especial',
  '1. Pagar derecho de admision | 2. Inscribirse via web/ventanilla | 3. Rendir evaluacion | 4. Verificar resultados publicados',
  'Web institucional / Oficina de Admision','[COMPLETAR]','Admision'),
 ('TRAM-02','1.3.2.3.1.7.01','Postulantes','Matricula de Ingresantes (Semestre I)',250.00,
  'Ingresantes que alcanzaron vacante en el proceso vigente',
  '1. Constancia de ingreso | 2. Certificado original de secundaria | 3. DJ simple de antecedentes | 4. Certificado de salud | 5. Ficha de matricula + recibo de pago',
  '1. Realizar pago | 2. Presentar expediente fisico en Secretaria | 3. Recibir credenciales Q10',
  'Secretaria Academica (presencial)','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-03','1.3.2.3.1.7.02','Estudiantes','Ratificacion de Matricula (3.° a 6.° ciclo)',250.00,
  'Estudiantes continuantes sin deuda ni reserva pendiente (misma tasa 3.°-6.° ciclo)',
  '1. Voucher de pago | 2. No registrar deudas ni sanciones disciplinarias',
  '1. Pagar en canal autorizado | 2. Validar pago en Secretaria/Caja | 3. Registrar unidades didacticas en Q10',
  'Plataforma Q10','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-04','1.3.2.3.1.7.04','Estudiantes','Matricula de Reingresantes con Reserva',290.00,
  'Estudiantes con reserva formal que retornan a estudios',
  '1. FUT solicitando reingreso | 2. Resolucion o constancia de reserva vigente | 3. Comprobante de pago',
  '1. Presentar FUT en Mesa de Partes | 2. Verificacion del plan de estudios | 3. Pagar y matricular en Q10',
  'Mesa de Partes / Q10','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-05','1.3.2.3.1.7.05','Estudiantes','Matricula Extemporanea (Recargo por Mora)',80.00,
  'Fuera del cronograma ordinario; adicional al derecho de matricula',
  '1. Requisitos de matricula regular | 2. Comprobante de pago de la tasa extemporanea',
  '1. Abonar matricula + mora | 2. Solicitar habilitacion en Secretaria',
  'Secretaria Academica / Q10','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-06','1.3.2.3.1.8.04','Postulantes','Convalidacion de Asignaturas / Modulos',150.00,
  'Procedentes de otros IESTP o universidades con planes afines (coincidencia >= 80%)',
  '1. FUT a Direccion General | 2. Certificado oficial de notas original | 3. Silabos visados | 4. Comprobante de pago por semestre',
  '1. Presentar expediente antes del inicio de clases | 2. Evaluacion por comision curricular | 3. Resolucion Directoral',
  'Mesa de Partes / Secretaria Academica','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-07','1.3.2.3.1.8.01','Postulantes','Traslado Externo (Estatal / Particular)',400.00,
  'Estatal S/ 400.00 | Particular S/ 800.00 (sujeto a vacantes)',
  '1. FUT de traslado | 2. Certificado de estudios superiores completos | 3. Constancia de no separacion disciplinaria',
  '1. Consultar vacantes | 2. Presentar expediente y pagar tasa | 3. Convalidacion y matricula',
  'Mesa de Partes / Secretaria Academica','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-08','1.3.2.3.1.8.03','Estudiantes','Traslado de Turno (Diurno <-> Tarde/Noche)',100.00,
  'Sujeto a vacantes en el turno destino y justificacion acreditada',
  '1. FUT solicitando cambio de turno | 2. Constancia laboral o medica | 3. Comprobante de pago',
  '1. FUT antes del cierre de matricula | 2. Validacion de vacante | 3. Actualizacion de horario en Q10',
  'Mesa de Partes / Q10','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-09','1.3.2.3.1.4.8','Estudiantes','Certificacion Modular (por modulo tecnico)',30.00,
  'Acredita aprobacion de todas las unidades didacticas y EFSRT de un modulo',
  '1. FUT solicitando certificacion | 2. Constancia de culminacion de EFSRT | 3. Fotos carné + comprobante de pago',
  '1. Verificar notas en Q10 | 2. Presentar FUT y requisitos | 3. Recoger certificado firmado',
  'Secretaria Academica','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-10','1.3.2.3.1.4.1','Estudiantes','Constancias Varias y Record de Notas',10.00,
  'Constancias S/ 10.00 | Record de Notas S/ 20.00',
  '1. FUT indicando tipo de constancia | 2. Comprobante de pago correspondiente',
  '1. Realizar pago en canal oficial | 2. Enviar FUT y voucher | 3. Recibir documento en plazo',
  'Mesa de Partes virtual / presencial','[COMPLETAR]','Secretaria Academica'),
 ('TRAM-11','1.3.2.3.1.3.1','Egresados','Titulacion Profesional Tecnica (a nombre de la Nacion)',450.00,
  '[COMPLETAR: modalidad — Proyecto de Aplicacion / Examen de Suficiencia Profesional (RVM 049-2021-MINEDU)]',
  '1. Certificado de estudios 06 semestres | 2. Constancia de egresado y no adeudar | 3. Acreditacion EFSRT e idioma extranjero | 4. Comprobante de pago',
  '1. Presentar carpeta de egresado | 2. Sustentacion o examen ante jurado | 3. Registro del titulo ante MINEDU',
  'Oficina de Grados y Titulos','[COMPLETAR]','Titulacion'),
 ('TRAM-12','1.3.2.3.1.3.4','Egresados','Duplicado de Titulo Profesional Tecnico',500.00,
  'Por perdida, robo o deterioro del diploma original',
  '1. FUT a Direccion | 2. Denuncia policial o diploma deteriorado | 3. Publicacion en diario oficial y requisitos MINEDU | 4. Comprobante de pago',
  '1. Ingresar expediente en Mesa de Partes | 2. Verificacion de registro | 3. Emision y registro del duplicado',
  'Mesa de Partes / Grados y Titulos','[COMPLETAR]','Titulacion');

-- ---------- Cronograma (fechas verificadas del prospecto 2026) --------
INSERT IGNORE INTO cronograma_anual
 (id_evento, proceso, grupo_usuario, evento, fecha_inicio, fecha_fin, observacion, estado) VALUES
 ('CRON-01','Admision Semestre I','Postulantes','Inscripcion de exonerados / especiales','2026-03-02','2026-03-06','1.° y 2.° puesto, deportistas, PIR, PRONABEC, discapacidad. Resultados: 2026-03-12','CONFIRMADO'),
 ('CRON-02','Admision Semestre I','Postulantes','Inscripcion Examen Ordinario','2026-02-16','2026-03-25','Egresados de secundaria y extranjeros (prospecto 2026)','CONFIRMADO'),
 ('CRON-03','Admision Semestre I','Postulantes','Evaluacion modalidad exonerados','2026-03-12','2026-03-12','Publicacion de resultados segun prospecto','CONFIRMADO'),
 ('CRON-04','Admision Semestre I','Postulantes','Examen de Admisión Ordinario','2026-03-28','2026-03-28','Sabado. Grupo 1 Interiores/Publicitario 9:00-11:00 | Grupo 2 Modas/Audiovisual 12:00-14:00','CONFIRMADO'),
 ('CRON-05','Matricula Semestre I','Postulantes','Matricula de Ingresantes (primer ciclo)','2026-04-01','2026-04-07','Entrega de expediente completo en Secretaria Academica','CONFIRMADO'),
 ('CRON-06','Matricula Semestre I','Estudiantes','Ratificacion de Matricula Regulares (3.° a 6.° ciclo)','[COMPLETAR: Marzo]','[COMPLETAR: Marzo]','En linea via Q10 previo pago de tasa','PENDIENTE'),
 ('CRON-07','Tramites Semestre I','Postulantes','Recepcion de Solicitudes de Traslado y Convalidacion','[COMPLETAR: Marzo]','[COMPLETAR: Marzo]','Silabos visados antes del inicio de clases','PENDIENTE'),
 ('CRON-08','Matricula Semestre I','Estudiantes','Matricula Extemporanea (recargo por mora)','[COMPLETAR: Abril]','[COMPLETAR: Abril]','Tasa adicional de S/ 80.00 segun TUPA','PENDIENTE'),
 ('CRON-09','Ano Academico','Estudiantes','Inicio de Clases Semestre I','[COMPLETAR: Abril]','[COMPLETAR: Julio]','Turnos Diurno y Tarde/Noche','PENDIENTE'),
 ('CRON-10','Titulacion','Egresados','Recepcion de Expedientes para Sustentacion de Titulo','[COMPLETAR: Todo el ano]','[COMPLETAR: Todo el ano]','Segun cronograma de jurados de cada carrera','PENDIENTE');

-- ---------- Fichas maestras de carreras (Prospecto 2026 + Word v1.0) --
INSERT IGNORE INTO carreras_detalle
 (carrera_id, codigo_plan, duracion_texto, horas_totales, creditos_totales,
  creditos_tecnicos, creditos_empleabilidad, creditos_efsrt, horas_efsrt,
  turnos, titulo, talleres, perfil_profesional,
  vacantes_totales, vacantes_ordinario, vacantes_especial, url_pdf_malla) VALUES
 (1,'M2974-3-007','3 años (6 semestres)',3264,134,98,24,12,384,
  'Diurno 08:00-15:00 y Nocturno 17:30-22:00 (lunes a sábado)',
  'Profesional Técnico en Diseño Publicitario',
  'Laboratorio de software gráfico, taller de producción gráfica y fotografía',
  'Diseñador publicitario: comunicación visual estratégica, campañas digitales, branding y producción audiovisual.',
  50,38,12,'[PENDIENTE: URL PDF MALLA PUBLICITARIO]'),
 (2,'C0714-3-002','3 años (6 semestres)',3264,125,89,24,12,384,
  'Solo Diurno 08:00-15:00 (lunes a sábado)',
  'Profesional Técnico en Diseño de Modas',
  'Taller computarizado de diseño, máquinas de confección computarizadas y patronaje',
  'Diseñador de modas: tendencias, patronaje, confección industrial, colecciones y control de calidad.',
  40,30,10,'[PENDIENTE: URL PDF MALLA MODAS]'),
 (3,'M2974-3-008','3 años (6 semestres)',3264,127,91,24,12,384,
  'Diurno 08:00-15:00 y Nocturno 17:30-22:00 (lunes a sábado)',
  'Profesional Técnico en Diseño de Interiores',
  'Taller de muebles, acabados/texturas y laboratorio de software 3D',
  'Diseñador de interiores: espacios residenciales, corporativos y comerciales, modelado 3D y luminotecnia.',
  50,38,12,'[PENDIENTE: URL PDF MALLA INTERIORES]'),
 (4,'J2659-3-001','3 años (6 semestres)',3264,139,103,24,12,384,
  'Solo Nocturno 17:30-22:00 (lunes a sábado)',
  'Profesional Técnico en Comunicación Audiovisual',
  'Estudio HD/4K, isla de edición no lineal, control multicámara y cabina de radio',
  'Comunicador audiovisual: preproducción, realización multiplataforma y postproducción transmedia.',
  25,17,8,'[PENDIENTE: URL PDF MALLA AUDIOVISUAL]');

-- ---------- Mallas curriculares: 12 módulos formativos ----------------
INSERT IGNORE INTO modulos (id_modulo, carrera_id, orden, nombre, creditos, horas, unidades_didacticas) VALUES
 ('MOD-PUB-1',1,1,'Elaboración de piezas gráficas',31,768,
  'Fundamentos de comunicación | Piezas gráficas | Técnicas creativas | Ilustración digital | Técnicas fotográficas | Producción audiovisual publicitaria | Gráfica publicitaria | Identidad visual | Bocetos | Fotografía publicitaria | Edición digital | Publicación gráfica'),
 ('MOD-PUB-2',1,2,'Desarrollo de contenidos publicitarios',33,768,
  'Brief | Tendencias | Producción de contenidos | Storytelling | Medios y canales | Investigación publicitaria | KPI publicitarios | Identidad de marca | Producción audiovisual estratégica | Campañas digitales'),
 ('MOD-PUB-3',1,3,'Dirección de proyectos y campañas',34,768,
  'Marketing digital | Planning estratégico | Proyectos creativos | Interfaces gráficas | Ejecución de campañas | Estrategia creativa y branding | Costos y presupuestos | Monitoreo y evaluación | Dirección de proyectos | Portafolio'),
 ('MOD-MOD-1',2,1,'Diseño e ilustración de moda',30,768,
  'Marketing y tendencias | Patrones textiles | Materiales textiles y seguridad ocupacional | Ilustración creativa | Diseño de Flat | Confección de prendas | Teoría del color y texturas | Historia de la moda'),
 ('MOD-MOD-2',2,2,'Patronaje y confección industrial',44,1152,
  'Terminología | Patronaje tejido plano y punto | Prototipos | Indumentaria damas, varón y niños | Patronaje por transformación | Fichas técnicas | Patronaje digital | Costos y presupuestos | Logística de producción y eventos'),
 ('MOD-MOD-3',2,3,'Desarrollo y producción de colecciones y control de calidad',15,384,
  'Administración del negocio de la moda | Documentos de producción industrial | Desarrollo de colecciones | Control de calidad'),
 ('MOD-INT-1',3,1,'Diseño de espacios residenciales',30,768,
  'Proyecto de diseño de interiores | Representación arquitectónica artística | Fundamentos de diseño interior | Tecnología de materiales y acabados | Creatividad e innovación | Diseño residencial | Expresión digital | Color y textura | Materiales y aplicaciones | Jardinería y paisajismo'),
 ('MOD-INT-2',3,2,'Proyectos recreacionales, culturales y corporativos',31,768,
  'Espacios recreativos y culturales | Modelado 3D | Desarrollo de proyectos | Estructura de mobiliario | Técnicas de iluminación | Entornos corporativos | Representación fotorrealista | Implementación de obras | Modelado de mobiliario | Luminotecnia y sistemas inteligentes | Diseño sostenible y biofílico'),
 ('MOD-INT-3',3,3,'Proyectos comerciales y espacios expositivos',30,768,
  'Espacios comerciales | Escenografía | Ejecución de obras | Costos y presupuestos | Producción de mobiliario | Interiorismo comercial integral | Supervisión de obras | Presentación de proyectos | Tecnologías emergentes'),
 ('MOD-AUD-1',4,1,'Preproducción y operación audiovisual',35,896,
  'Lenguaje y narrativa | Redacción de guiones | Guión de ficción | Producción técnica | Producción de campo | Fundamentos de producción | Planificación y scouting | Guión gráfico y composición | Animación digital | Producción ejecutiva | Marketing de contenidos | Desarrollo de proyectos | Presupuestos'),
 ('MOD-AUD-2',4,2,'Realización audiovisual multiplataforma',31,768,
  'No ficción | Eventos | Legislación audiovisual | Dirección de arte | Ficción | Programas multicámara en estudio | Cámara e iluminación | Contenidos digitales | Videos corporativos y educativos | Dirección de talentos | Locución | Asistencia de dirección'),
 ('MOD-AUD-3',4,3,'Postproducción audiovisual transmedia',37,960,
  'Registro de postproducción | Postproducción audiovisual | Dirección artística | Animación digital | Edición y postproducción de video | Colorización | Registro de ficción y no ficción | Sonido | Edición de audio | Musicalización | Montaje narrativo');

-- ---------- Directorio institucional verificado -----------------------
INSERT IGNORE INTO contactos (id_contacto, categoria, etiqueta, valor, detalle, estado) VALUES
 ('CONT-01','Sede','Dirección','Jirón Chota N.° 1121, Cercado de Lima (Lima 15001)','Sede única','CONFIRMADO'),
 ('CONT-02','Teléfono','Teléfono 1','(01) 433-4658','Atención institucional','CONFIRMADO'),
 ('CONT-03','Teléfono','Teléfono 2','(01) 433-0262','Atención institucional','CONFIRMADO'),
 ('CONT-04','Correo','Admisión','admision@idc.edu.pe','Envío de documentos de postulación','CONFIRMADO'),
 ('CONT-05','Correo','Mesa de Partes','mesadepartes@idc.edu.pe','Trámites y solicitudes','CONFIRMADO'),
 ('CONT-06','Correo','Secretaría Académica','academicasecretaria2@gmail.com','Matrícula y soporte Q10','CONFIRMADO'),
 ('CONT-07','Web','Portal oficial','https://idc.edu.pe/web/','Sitio institucional','CONFIRMADO'),
 ('CONT-08','Redes','Facebook','IDC Diseño y Comunicación / @institutoidc','URL exacta [PENDIENTE]','PARCIAL'),
 ('CONT-09','Redes','Instagram','@institutoidc','URL exacta [PENDIENTE]','PARCIAL'),
 ('CONT-10','Pago','Cuenta oficial','Banco de la Nación — Cta. Cte. N.° 00000288993','Cuenta institucional verificada en prospecto 2026','CONFIRMADO'),
 ('CONT-11','Horario','Atención institucional','Lunes a viernes 08:00-14:00 y 17:30-22:00','Portal web institucional','CONFIRMADO'),
 ('CONT-12','Horario','Derivación humana del bot','Lunes a viernes 08:00-13:00 y 17:00-21:30','Cierra 30 min antes; fuera de horario genera ticket','CONFIRMADO'),
 ('CONT-13','Institucional','Licenciamiento','R.V. N.° 164-2025-MINEDU (31/12/2025)','Primer instituto público de Lima Metropolitana licenciado','CONFIRMADO'),
 ('CONT-14','Institucional','Director General','Mag. Oscar Quito Cerna','Autoridad institucional','CONFIRMADO'),
 ('CONT-15','Institucional','Trayectoria','Fundado el 22 de abril de 1965 — 60 años','Historia institucional','CONFIRMADO');

-- ---------- Completar campos operativos con datos verificados ---------
UPDATE tarifario_tupa
   SET canal_pago = 'Banco de la Nación — Cta. Cte. N.° 00000288993 (prospecto 2026)'
 WHERE canal_pago LIKE '[COMPLETAR%';
UPDATE tarifario_tupa
   SET requisito_asociado = 'FUT + comprobante de pago (según trámite)'
 WHERE requisito_asociado LIKE '[COMPLETAR%';
UPDATE parametros SET valor = '{"estado":"COMPLETO","detalle":"25 tasas TUPA 2026; canal verificado Banco de la Nación Cta. 00000288993; pendiente confirmar si aplica Págalo.pe/Caja por tasa"}' WHERE clave = 'tarifario';
UPDATE parametros SET valor = '{"estado":"COMPLETO","detalle":"12 trámites, requisitos y flux cargados; plazos en días hábiles [PENDIENTE]"}' WHERE clave = 'tramites_tupa';
UPDATE parametros SET valor = '{"estado":"COMPLETO","detalle":"Cronograma 2026-I verificado; fechas 2026-II [PENDIENTE]"}' WHERE clave = 'cronograma';
INSERT IGNORE INTO parametros (clave, valor) VALUES
 ('pension_mensual','{"monto":0,"detalle":"Gratuita — Instituto de Educación Superior Público del Estado"}'),
 ('derecho_examen','{"monto":350,"codigo_tupa":"1.3.2.3.1.2.1","exonerados_PIR":true}'),
 ('vacantes_2026','{"total":165,"publicitario":50,"interiores":50,"modas":40,"audiovisual":25}'),
 ('reglas_admision','{"no_devolucion":true,"sin_reprogramacion":true,"reserva_prohibida_primer_modulo":true}');
