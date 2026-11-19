# 03 · Cuestionario de alcance para IDC

> Objetivo: cerrar en **una reunión de 45 minutos** las decisiones que hoy bloquean el desarrollo.
> Cada pregunta trae una **respuesta por defecto** (lo que asumiremos si IDC no responde). Así el proyecto nunca se detiene: solo cambia de supuesto.

## Bloque A · Datos y sistemas

| # | Pregunta | Respuesta por defecto si no hay respuesta |
|---|---|---|
| A1 | ¿Q10 es el sistema académico oficial? ¿Qué módulos cubre (matrícula, notas, pagos)? | Q10 es la fuente de verdad académica |
| A2 | ¿Cuál es la clave real del alumno en Q10: **DNI** o **código de alumno**? | Código de alumno; el DNI es solo dato de contacto |
| A3 | ¿Se puede obtener una exportación del padrón de matriculados? ¿Con qué frecuencia? | Export CSV semanal, no conexión en tiempo real |
| A4 | ¿Qué campos puede consultar el bot sin riesgo: carrera, ciclo, estado? ¿Y notas o estado de pagos? | Solo carrera, ciclo y estado (no notas ni pagos) |
| A5 | ¿Existe un entorno de pruebas o se trabaja con datos enmascarados? | Copia enmascarada, sin DNI reales |
| A6 | ¿Dónde viven el tarifario, el cronograma y el TUPA? ¿Quién los actualiza? | Archivo Excel de secretaría, actualización mensual |
| A7 | ¿La base institucional está en la nube o en un servidor local? ¿Permite conexión externa? | Servidor local; se pedirá exportación o VPN |

**Bloquea:** integración real con el padrón (R11/F4). Mientras tanto se usa `seed` sintético.

## Bloque B · Alcance funcional

| # | Pregunta | Respuesta por defecto |
|---|---|---|
| B1 | ¿Cuáles son las **20 consultas más frecuentes**? ¿Pueden compartir un export de WhatsApp/correo del último mes? | Se usan las 12 FAQ de los documentos |
| B2 | ¿El bot debe entregar datos personales (notas, pagos, matrícula) o solo información general? | **Solo información general**; lo personal se deriva |
| B3 | ¿Qué significa «derivar»: correo, teléfono, formulario o un WhatsApp de asesor? | Correo `admision@idc.edu.pe` + ticket interno |
| B4 | ¿Cuál es el horario real de atención administrativa? ¿Hay turno tarde? | L-V 08:00–13:00 y 17:00–21:30 |
| B5 | ¿Hay un plazo de respuesta comprometido para los tickets? | 1 día hábil |
| B6 | ¿Solo español o también quechua/inglés? | Solo español |

**Bloquea:** el diseño del menú del estudiante (contradicción R6) y las métricas.

## Bloque C · WhatsApp y Meta

| # | Pregunta | Respuesta por defecto |
|---|---|---|
| C1 | ¿IDC ya usa WhatsApp Business (app) con un número? ¿Cuál? | Número nuevo dedicado |
| C2 | ¿Existe Meta Business Manager de IDC? ¿Está verificado con RUC? | Hay que crearlo y verificarlo con RUC del instituto |
| C3 | ¿La factura de Meta la paga IDC con su tarjeta o la pagamos nosotros y refacturamos? | La paga IDC directamente |
| C4 | ¿Qué **nombre visible** quieren en WhatsApp? (debe aprobarlo Meta) | `IDC Admisión` |
| C5 | ¿Pueden comprar un chip nuevo o dar de baja el número actual de WhatsApp? | Chip nuevo |
| C6 | ¿Hacen anuncios *click-to-WhatsApp*? (los mensajes de esa entrada son gratis 24 h) | No por ahora |

> **Moneda de facturación:** elegir **PEN** al crear la cuenta de mensajería. Meta no permite cambiarla después (la tarjeta en soles ya existe desde abril de 2026). Si se elige USD, queda atado al tipo de cambio.

**Bloquea:** todo lo de producción (R13). Sin Business Manager verificado no hay número.

## Bloque D · Privacidad y legal (Ley 29733)

| # | Pregunta | Respuesta por defecto |
|---|---|---|
| D1 | ¿Tienen política de privacidad publicada y un responsable de tratamiento de datos? | Se redacta una; responsable: secretaría general |
| D2 | ¿Qué texto de consentimiento aceptan al primer contacto? | Consentimiento explícito antes de pedir DNI |
| D3 | ¿Cuánto tiempo conservan conversaciones y leads? | 90 días de logs; leads 1 año |
| D4 | ¿Cómo atienden hoy los derechos ARCO? | Correo del responsable de datos |
| D5 | ¿Se recolectan datos de menores de 16–17 años (postulantes)? | Sí: consentimiento del tutor para el piloto |

**Bloquea:** activar la captura de DNI en producción. Sin consentimiento, el bot no pide DNI.

## Bloque E · Operación y contenido

| # | Pregunta | Respuesta por defecto |
|---|---|---|
| E1 | ¿Quién atiende los tickets y en qué herramienta? | Secretaría, bandeja de correo compartida |
| E2 | ¿Quién actualiza tarifas, cronograma y TUPA? ¿Cada cuánto? | Secretaría, mensual |
| E3 | ¿Qué presupuesto mensual hay para Meta, hosting y mantenimiento? | S/ 300–800 (ver `04-costos-operacion.md`) |
| E4 | ¿Qué métricas quieren en el reporte mensual? | Conversaciones, contención, derivaciones, tiempo de respuesta |
| E5 | ¿Quién aprueba el contenido antes de publicarlo? | Coordinación académica |

**Bloquea:** la derivación real (F2) y el mantenimiento (F7).

## Bloque F · Criterios de aceptación del piloto

| # | Pregunta | Respuesta por defecto |
|---|---|---|
| F1 | ¿Cuántas conversaciones y durante cuánto tiempo dura el piloto? | 4 semanas, mínimo 150 conversaciones |
| F2 | ¿Qué porcentaje de contención se considera éxito? | ≥ 60 % sin derivación |
| F3 | ¿Qué debe hacer el bot si se equivoca? | Disculparse y derivar; nunca inventar |
| F4 | ¿Fecha de la demo y quién firma la aceptación? | PENDIENTE |

## Matriz de desbloqueo

| Respuesta | Desbloquea |
|---|---|
| C2 + C4 + C5 | Número de WhatsApp y mensajes reales |
| A2 + A3 + A5 | Integración con Q10 |
| B2 | Menú del estudiante definitivo |
| D2 + D3 | Captura de DNI en producción (Ley 29733) |
| E1 + B3 | Derivación humana con SLA |
| A6 + E2 | Contenido dinámico con fecha de vigencia |
| E3 | Presupuesto y modelo de costos aprobado |
