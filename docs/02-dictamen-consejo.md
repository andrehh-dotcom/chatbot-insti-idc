# 02 · Dictamen del Consejo de Arquitectura

> Método: protocolo `architectural-courtroom` (Defensor / Fiscal / Juez) aplicado a la especificación de 12 láminas.
> Fecha: 19-nov-2026, previo a cualquier línea de código de producción.

## 1. Abogado Defensor — qué está bien y por qué

La especificación demuestra madurez poco común para un proyecto académico: separa audiencias, distingue contenido estático de dinámico y anticipa el ciclo «identificar necesidad → entregar → derivar». El modelo de datos mapea cada fuente a su función y evita el «todo en una tabla». La regla de no entregar información personal es la decisión de diseño más valiosa: reduce la superficie de riesgo legal y acota el alcance.

Valor inmediato habilitado: (1) un MVP de FAQ + captación de leads es construible **hoy**, sin accesos de IDC; (2) el flujo de DNI ofrece verificación de bajo coste; (3) los tickets fuera de horario dan cobertura real sin atención humana 24/7. La estructura por láminas se traduce directamente a tareas.

**Postura:** es una base sólida. Le faltan decisiones de plataforma y operación, no de concepto.

## 2. Fiscal Auditor — hallazgos

| ID | Sev. | Lámina | Hallazgo | Riesgo | Mitigación |
|---|---|---|---|---|---|
| F1 | **P0** | L05, L07 | DNI como credencial y clave de acceso; respuesta binaria «encontrado / no encontrado» | El DNI es dato personal (Ley 29733). 8 dígitos son enumerables y la respuesta revela pertenencia al padrón. Sin consentimiento, cifrado ni auditoría. | DNI como identificador + segundo factor (fecha de nacimiento). Respuesta neutra. Rate-limit. Cifrado en tránsito y reposo. No registrar DNI en claro. |
| F2 | **P0** | L02, L05 | Consola de atención humana inexistente | «Consola Admisión o Secretaría» no tiene componente, dueño ni SLA; los tickets quedan huérfanos. La promesa central no se cumple. | MVP de cola de tickets (vista web o CSV) con un responsable y confirmación al usuario. |
| F3 | **P0** | L01, L10, L11 | «24/7» y «SIM para SMS» frente a Cloud API | Cloud API solo permite iniciar conversación con **plantilla aprobada**; fuera de la ventana de 24 h no se puede responder libremente. El requisito de SIM describe la API antigua. | Cloud API. Plantillas definidas y aprobadas. Alcance real: respuesta continua a quien escribe, notificación proactiva solo con plantilla. |
| F4 | **P0** | L07 | Sincronización con Q10 asumida | El DNI puede no ser la clave real en Q10 (suele ser código de alumno). Sin accesos ni esquema, «tiempo real» es un supuesto. Datos viejos = respuestas erróneas. | Mock/seed hoy. Contrato de sincronización por lote. Confirmar PK y frecuencia con IDC antes de integrar. |
| F5 | **P1** | L07 | Logs con PII (`dni_usuario`, `texto_no_entendido`) | Sin retención ni seudonimización se incumple minimización y finalidad. | Hash del DNI, retención 90 días con purga, no persistir texto libre sin limpiar. |
| F6 | **P1** | L02, L10, L11 | «Chatbot local» vs Cloud API | La preferencia de infraestructura propia no puede incluir el transporte: WhatsApp pasa por Meta. Queda sin definir dónde viven los datos. | Híbrido: bot y datos en servidor propio; Meta solo transporte. Declararlo en la política de privacidad. |
| F7 | **P1** | L08 | Mantenimiento de contenido sin proceso | «Secretaría actualizará los datos» sin editor, validación ni versionado. Tarifas y cronograma se desactualizan sin control. | Tabla de contenido versionada, formulario/CSV simple, dueño por fuente y fecha de vigencia. |
| F8 | **P2** | L09 | Fallback sin métricas | No se define cómo medir contención, derivaciones correctas ni satisfacción. | Contadores por intención, derivación y resolución. |
| F9 | **P2** | L09 | «Hora del servidor» sin zona horaria | Un host en UTC evalúa mal los turnos 08:00–13:00 y 17:00–21:30. | Fijar `America/Lima` explícitamente. |
| F10 | **P2** | L07, L11 | Escalabilidad / multi-sede | DNI como PK colisiona al reutilizar el esquema en otra sede. | Añadir `sede` a las claves; no es prioridad ahora. |

## 3. Juez Arquitecto — veredicto

| Bloque | Decisión |
|---|---|
| **Canal WhatsApp** | Aprobar **Cloud API** como único transporte. Rechazar el modelo «SIM para SMS». Matizar «24/7»: respuesta continua a conversaciones iniciadas; proactividad solo con plantilla aprobada. |
| **Modelo de datos** | Aprobar con dos correcciones obligatorias: (a) el DNI deja de ser credencial única; (b) logs seudonimizados y con purga. Separar padrón (personal) de contenido institucional. |
| **Identidad / seguridad** | **Rechazar** la respuesta binaria «encontrado/no encontrado». Respuesta neutra + segundo factor + rate-limit + cifrado. |
| **Integración Q10** | **Bloqueada por tercero.** Construir con mock/seed. Esquema y clave primaria: PENDIENTE de IDC. |
| **Operación / soporte** | La consola de tickets es **requisito de salida**, no opcional. Sin ella no se activa la derivación. |
| **Despliegue** | Híbrido: aplicación y datos en servidor propio (cumple «local»); Meta como transporte. |

### Hoja de ruta (4 semanas, por dependencia)

| Semana | Entregable | Dependencia |
|---|---|---|
| 1 | Modelo de datos corregido; reglas de minimización; contenido estático de 4 carreras, TUPA y tarifario en seed | Ninguna |
| 2 | Bot núcleo: menús, FAQ, validación con seed, fallback, tickets, logs seudonimizados | Número de WhatsApp (Meta/IDC) solo para producción |
| 3 | Derivación y consola mínima de tickets (web o CSV) con horario `America/Lima` | Responsable de atención (IDC) |
| 4 | Plantillas Meta, pruebas de escenarios críticos, política de privacidad y documentación | Verificación de negocio y método de pago (IDC) |

**Se autoriza iniciar el desarrollo** con las correcciones F1–F5. Las integraciones con Q10 y Meta se declaran **hitos condicionados**, no supuestos.

## 4. Resoluciones que se aplican desde ya en este repositorio

1. `IDENTITY_MODE=secure` por defecto: DNI + fecha de nacimiento (`DDMM`); 2 intentos y derivación.
2. Logs con `sha256(dni)[:16]`; nunca DNI en claro.
3. Zona horaria `America/Lima` en configuración, no la del host.
4. Cola de tickets persistida desde el día 1 (aunque la consola sea mínima).
5. El LLM es opcional: el esqueleto funciona con recuperación determinista (coste de IA = $0).
6. Contenido sin fecha de vigencia o marcado `pendiente` **no se responde como dato oficial**.

> Nota: F1 se complementa con el criterio de la Ley 29733 y su Reglamento (D.S. 016-2024-JUS). La redacción de la política de privacidad y el consentimiento requiere revisión legal: queda **PENDIENTE**.
