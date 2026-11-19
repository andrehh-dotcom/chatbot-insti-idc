# 01 · Diagnóstico de los dos documentos

> Lectura completa de los 11 páginas del informe académico y las 12 láminas de la especificación de arquitectura.
> Fecha del análisis: 19-nov-2026.

## 1. Qué es cada documento

| Documento | Naturaleza | Rol real en el proyecto | Estado |
|---|---|---|---|
| `CHATBOT IDC INFORME.docx.pdf` (11 pp.) | Informe académico — curso *Inteligencia artificial y machine learning*, VIII ciclo | Marco, objetivos, estado del arte y **lista de tecnologías candidatas** (no decisiones) | Sirve como justificación; no es especificación técnica |
| `Arquitectura_Chatbot_WhatsApp_IDC.pptx.pdf` (12 láminas, oct-2026) | Especificación de arquitectura de información | Flujos por perfil, modelo de datos propuesto, horarios, dependencias | **Es la base del proyecto**; tiene huecos que bloquean la implementación |

El propio informe advierte: *«estos datos técnicos aún pueden variar, dependiendo de las futuras reuniones con IDC»*. Por tanto, nada del stack está cerrado.

## 2. Requisitos → decisión técnica

| # | Requisito (origen) | Decisión propuesta | Estado |
|---|---|---|---|
| R1 | Cuatro perfiles: postulante, estudiante, egresado, información general (L03) | Menú de 4 rutas; estado de sesión por número de WhatsApp | Listo para construir |
| R2 | 4 carreras técnicas de 3 años, título a nombre de la Nación (informe §1.1) | Contenido estático versionado (`data/kb.json`) | Listo (faltan PDFs oficiales) |
| R3 | FAQ: carreras, admisión, costos, horarios, trámites, titulación (L03–L06) | Motor de recuperación local por palabras clave; LLM opcional | Listo |
| R4 | Captura de leads antes de mostrar opciones (L04) | Formulario conversacional secuencial + `leads` | Listo |
| R5 | Validación de estudiante por DNI «en tiempo real» (L05) | **Cambiado**: DNI + segundo factor; consulta a repositorio con caché | Requiere corrección de seguridad (F1) |
| R6 | Menú del estudiante: matrícula, trámites, Q10, pagos | Solo información **general**; datos personales se derivan o se autentican | **Contradicción a resolver con IDC** |
| R7 | Derivación a humano (L02, L09) | Cola de tickets + aviso al área; sin consola real no se cumple | Bloqueado por definición de operación (F2) |
| R8 | Horarios L-V 08:00–13:00 y 17:00–21:30; fuera de horario, ticket (L09) | Regla en `America/Lima`, no hora del servidor | Listo (corregir TZ, F9) |
| R9 | Fallback tras 2 intentos → elegir Admisión/Secretaría (L09) | Estado `humano` con contador de fallos | Listo |
| R10 | Contenido dinámico: cronograma, tarifario, TUPA (L07–L08) | Tabla `parametros` con fecha de vigencia y responsable | Listo el mecanismo; faltan los datos |
| R11 | Validación contra padrón de matriculados (L05, L07) | Adaptador `StudentRepository`; hoy SQLite seed; mañana Q10 | Bloqueado por accesos IDC |
| R12 | Logs de intenciones y texto no entendido (L07) | Log seudonimizado (hash de DNI), retención 90 días | Listo, con corrección F5 |
| R13 | WhatsApp oficial (L10) | WhatsApp Business **Cloud API** (transporte) | Bloqueado por Meta Business de IDC |
| R14 | Número nuevo con SIM para SMS (L10) | El número solo se usa para recibir el OTP una vez; no requiere SIM en el servidor | Aclarar con IDC |
| R15 | «Chatbot local» (pedido del equipo) | Aplicación y datos en infraestructura propia; Meta solo transporta | Decisión de arquitectura (F6) |
| R16 | Entregable de la próxima reunión: arquitectura de información por perfil (informe §3.4.3) | Este repositorio + especificación vigente | **Cubierto** |

## 3. Contradicciones entre los dos documentos

1. **Privacidad vs menú personalizado.**
   El informe afirma que el bot *«responde únicamente información institucional de carácter general»* y deriva lo personal. La lámina 05, en cambio, ofrece al estudiante validado «matrícula y cronograma», «pagos y cuentas» y «trámites». Si el bot dice el estado de cuenta de una persona, eso **es** información personal. Hay que elegir: (a) solo información general, o (b) autoservicio autenticado con segundo factor. No se puede prometer ambas.

2. **Canal.**
   El informe incluye «Widget Web / Facebook Messenger»; la especificación es solo WhatsApp. **Decisión:** WhatsApp exclusivamente en el MVP; el widget web queda fuera de alcance.

3. **Motor.**
   El informe propone RAG/OpenAI/Dialogflow/Rasa; la especificación describe menús y flujos fijos. **Decisión:** híbrido — menú determinista para transacciones (captura, DNI, tickets) y búsqueda documental para FAQ. El LLM es una capa opcional, no el esqueleto.

4. **Horarios y calendario.**
   El informe promete «consulta de horarios y calendario académico»; la lámina 06 los trata como contenido casi estático. **Decisión:** tabla de parámetros con fecha de vigencia; sin fecha vigente, el bot no responde.

5. **«Número con SIM activa para SMS».**
   Describe el flujo de la API on-premise (retirada). Con Cloud API el número se verifica con un código una sola vez y no necesita SIM en el servidor. **Decisión:** Cloud API; el número puede ser un móvil corporativo existente (si se da de baja de la app de WhatsApp).

6. **«Local» vs Cloud API.**
   WhatsApp no se puede autoalojar: los mensajes pasan por Meta. **Decisión:** «local» = bot, base de datos y conocimiento en infraestructura propia; Meta solo como transporte.

## 4. Huecos que ningún documento cubre

- **Consola de atención humana**: no existe diseño, dueño, herramienta ni SLA. Sin ella, «derivar a un asesor» es solo un texto con un correo.
- **Plantillas y ventana de 24 h**: no se define qué mensajes se envían fuera de la ventana ni quién aprueba plantillas en Meta.
- **Privacidad**: no hay política, texto de consentimiento, plazo de retención ni procedimiento ARCO (Ley 29733 y su Reglamento, D.S. 016-2024-JUS).
- **Métricas**: no hay definición de contención, satisfacción, tiempo de primera respuesta ni derivaciones correctas.
- **Mantenimiento de contenido**: «secretaría actualizará los datos» sin editor, validación ni versionado.
- **Entorno de pruebas**: falta número de prueba y juego de datos sintéticos.
- **Anti-abuso**: sin límite de mensajes por usuario ni bloqueo de spam.
- **Costo**: ningún documento estima el costo mensual de Meta ni de operación. Ver `04-costos-operacion.md`.

## 5. Qué se puede construir ya y qué está bloqueado

| Se puede construir hoy (sin IDC ni Meta) | Bloqueado por terceros |
|---|---|
| Menú, FAQ, captura de leads | Número de WhatsApp verificado (Meta + IDC) |
| Validación con padrón simulado | Esquema y accesos reales de Q10 (IDC) |
| Reglas de horario y tickets | Consola/área que atiende los tickets (IDC) |
| Logs seudonimizados y métricas | Tarifario, cronograma y TUPA oficiales (IDC) |
| Simulador de conversación para demo | Aprobación de plantillas y método de pago (IDC/Meta) |
| Costos con tarifas públicas | Presupuesto aprobado por la institución |

**Conclusión del diagnóstico:** la especificación es una buena base conceptual, pero no es implementable tal cual. Tres correcciones son obligatorias antes de escribir código de producción: identidad (F1), consola de derivación (F2) y alcance real de la ventana de 24 h (F3). El resto se puede construir con datos simulados.
