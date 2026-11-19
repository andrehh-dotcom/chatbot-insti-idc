# 05 · Avance ejecutivo — Chatbot WhatsApp IDC

**Fecha:** 19-nov-2026 · **Equipo:** 6 integrantes (VIII ciclo, IA y ML) · **Repositorio:** `chatbot-insti`

## El problema en tres líneas

IDC atiende postulantes, estudiantes y egresados por canales saturados (teléfono, correo, presencial). Las consultas se repiten: carreras, admisión, costos, horarios, trámites y titulación. La institución quiere un chatbot en WhatsApp con respuestas 24/7 y derivación a un asesor cuando haga falta.

## Qué se entregó en este avance

| Entregable | Estado | Dónde |
|---|---|---|
| Diagnóstico de los dos documentos (requisitos, contradicciones, huecos) | Completo | `docs/01-diagnostico-documentos.md` |
| Dictamen del Consejo de Arquitectura con 10 hallazgos priorizados | Completo | `docs/02-dictamen-consejo.md` |
| Cuestionario de alcance para IDC (33 preguntas con respuesta por defecto) | Completo | `docs/03-cuestionario-idc.md` |
| Modelo de costos con tarifas oficiales de Perú | Completo | `docs/04-costos-operacion.md` |
| MVP ejecutable: 4 flujos, chat web, SQLite, WhatsApp en mock y LLM opcional | Completo | `app/`, `static/`, `scripts/`, `tests/` |
| Entorno controlado: imagen Docker, compose y CI | Completo | `Dockerfile`, `docker-compose.yml`, `.github/workflows/ci.yml` |
| Repositorio GitHub con colaborador | Creado; falta alta del colaborador | `github.com/ImBoolean-2/chatbot-insti` |

## Cinco conclusiones que cambian el plan

1. **La «validación por DNI» no es aceptable tal como está.** Ocho dígitos son adivinables y la respuesta «encontrado / no encontrado» revela quién está matriculado. Se corrige con un segundo factor (fecha de nacimiento) y respuesta neutra; ya está en el MVP.
2. **La promesa «24/7» es solo para conversaciones que inicia el usuario.** Fuera de la ventana de 24 h, WhatsApp exige una plantilla aprobada. Si IDC quiere avisar «su ticket fue atendido», hay que aprobar plantillas y pagarlas.
3. **Sin consola de atención humana no hay derivación.** Hoy «derivar» es un correo. Se necesita una cola de tickets con dueño y plazo; el MVP ya la persiste.
4. **El costo lo define el número de respuestas del bot, no la IA.** Cada mensaje entregado cuesta S/ 0.0998 en Perú. Con 1.000 conversaciones/mes y 6 mensajes: **S/ 499 de Meta**. Con 4 mensajes: **S/ 299**. El LLM es, como máximo, el 10 % del costo.
5. **Hay una contradicción de alcance que IDC debe resolver:** ¿el bot solo informa, o también consulta datos personales del estudiante (pagos, notas, matrícula)? Hacer lo segundo exige autenticación fuerte y consentimiento; hacer lo primero es mucho más barato y seguro.

## Costo mensual estimado (tarifas vigentes al 19-nov-2026)

| Escenario | Conversaciones/mes | Costo Meta | Total estimado |
|---|---|---|---|
| Piloto | 300 | USD 24 | **USD 33 (S/ 110)** |
| Operación normal | 1.000 | USD 150 | **USD 159 (S/ 529)** |
| Pico de admisión | 3.000 | USD 510 | **USD 534 (S/ 1.777)** |

No incluye campañas de marketing (USD 0.0703 por mensaje) ni hardware. Detalle y fuentes en `04-costos-operacion.md`.

## Decisiones que necesitamos de IDC (en orden de impacto)

| # | Decisión | Si no llega |
|---|---|---|
| 1 | ¿Solo información general o también datos personales? | Se construye solo información general |
| 2 | ¿Quién es dueño del Meta Business Manager y paga la factura? | No hay número de WhatsApp |
| 3 | ¿Cuál es la clave del alumno en Q10 y cómo se exporta el padrón? | Se sigue con datos simulados |
| 4 | ¿Quién atiende los tickets y con qué plazo? | La derivación queda como correo |
| 5 | ¿Quién actualiza tarifas, cronograma y TUPA? | Contenido marcado «PENDIENTE», no se responde |
| 6 | ¿Texto de consentimiento y plazo de retención? | No se pide DNI en producción |

## Próximos 14 días

1. Reunión de alcance con IDC usando el cuestionario (45 min).
2. Publicar la especificación corregida y el modelo de datos definitivo.
3. Conectar el adaptador al padrón real (o a la exportación CSV) en un entorno de pruebas.
4. Desplegar el bot en un VPS y activar el número de prueba de Meta.
5. Probar 8 escenarios críticos y medir contención con 150 conversaciones.

## Demo sin credenciales

Con Docker (recomendado, funciona igual en Windows 11):

```bash
docker compose up --build -d   # abre http://localhost:8000
```

Sin Docker, con Python 3.11+:

```bash
make install   # crea .venv e instala dependencias
make sim       # conversación guiada por consola, sin Meta
make test      # 35 pruebas: flujos, LLM simulado y API
make run       # chat y webhook en http://127.0.0.1:8000
```

## Pendientes declarados

- `PENDIENTE`: dirección exacta, tarifario, cronograma y TUPA oficiales.
- `PENDIENTE`: accesos a Q10 y esquema real de datos.
- `PENDIENTE`: cuenta de Meta Business de IDC, número y método de pago.
- `PENDIENTE`: revisión legal de la política de privacidad (Ley 29733).
- `PENDIENTE`: alta del colaborador `andrehuapaya21@gmail.com` (la cuenta de GitHub no existe; la API solo invita por *username*).
