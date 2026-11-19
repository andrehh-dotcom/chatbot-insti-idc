# chatbot-insti · Chatbot WhatsApp IDC

Asistente conversacional para el **Instituto de Diseño y Comunicación (IDC)**, Lima, Perú.
Atiende postulantes, estudiantes, egresados y consultas generales por WhatsApp, captura leads,
responde FAQ institucional y deriva a atención humana.

> Estado: **avance de arquitectura + esqueleto local ejecutable**. No está conectado a Meta ni a Q10.
> Todo lo que depende de terceros está marcado `PENDIENTE` en la documentación.

## Qué incluye

| Documento | Contenido |
|---|---|
| [`docs/01-diagnostico-documentos.md`](docs/01-diagnostico-documentos.md) | Requisitos, contradicciones y huecos de los dos PDFs del proyecto |
| [`docs/02-dictamen-consejo.md`](docs/02-dictamen-consejo.md) | Auditoría Defensor/Fiscal/Juez con 10 hallazgos priorizados |
| [`docs/03-cuestionario-idc.md`](docs/03-cuestionario-idc.md) | 33 preguntas para cerrar el alcance (con respuesta por defecto) |
| [`docs/04-costos-operacion.md`](docs/04-costos-operacion.md) | Costos oficiales de WhatsApp en Perú y 3 escenarios |
| [`docs/05-avance-ejecutivo.md`](docs/05-avance-ejecutivo.md) | Resumen de una página para la reunión |
| [`docs/06-escenarios-prueba.md`](docs/06-escenarios-prueba.md) | Casos de prueba y criterios de aceptación |
| [`docs/avance.html`](docs/avance.html) | Brief imprimible (A4) |
| [`docs/00-prompt-mejorado.md`](docs/00-prompt-mejorado.md) | Cómo se convirtió el pedido en esta especificación |

## Arranque rápido (sin credenciales de Meta)

Requiere Python 3.11+.

```bash
make install    # crea .venv e instala dependencias
make sim        # conversación completa por consola, modo mock
make test       # 8 escenarios críticos automatizados
make run        # webhook en http://127.0.0.1:8000
```

Verificar el webhook (lo mismo que hará Meta):

```bash
curl "http://127.0.0.1:8000/webhook?hub.mode=subscribe&hub.verify_token=idc-demo&hub.challenge=ping"
# → ping
```

## Arquitectura

```
WhatsApp (Cloud API)
        │  webhook
        ▼
┌──────────────────────────────┐
│  app/main.py  (FastAPI)      │
│  verify + receive            │
└──────────────┬───────────────┘
               ▼
┌──────────────────────────────┐        ┌──────────────────────┐
│  app/router.py               │───────▶│  app/rag.py          │
│  estados por sesión:         │        │  FAQ local (sin LLM) │
│  menú · postulante · DNI ·   │        └──────────────────────┘
│  egresado · info · humano    │
└───────┬──────────────┬───────┘
        ▼              ▼
┌───────────────┐  ┌──────────────────────────┐
│ app/whatsapp  │  │ app/repositories.py      │
│ Mock / Cloud  │  │ SQLite (seed) │ Q10      │
└───────────────┘  └──────────────────────────┘
```

## Decisiones de diseño

- **Local de verdad, salvo el transporte.** La aplicación, la base de datos y el conocimiento viven en
  infraestructura propia. WhatsApp obliga a pasar por Meta: eso no se puede autoalojar.
- **Sin LLM obligatorio.** La recuperación es determinista: no alucina y cuesta USD 0. El LLM queda como
  capa opcional cuando el volumen de FAQ lo justifique.
- **Identidad con segundo factor.** DNI + fecha de nacimiento (`DDMM`), 2 intentos y respuesta neutra.
  El DNI nunca se guarda en claro en los logs (hash truncado).
- **Presupuesto de mensajes.** Cada saliente cuesta dinero: el router agrupa respuestas y evita
  confirmaciones innecesarias.
- **Contenido con vigencia.** Lo que está `pendiente` no se responde como dato oficial.

## Estructura

```
app/            lógica del bot (webhook, router, datos, WhatsApp)
data/           esquema, seed sintético y base de conocimiento
scripts/        simulador de conversación
tests/          pruebas de los flujos críticos
docs/           diagnóstico, dictamen, alcance, costos y avance
```

## Configuración

Copia `.env.example` a `.env` y ajusta. Por defecto corre en `WHATSAPP_MODE=mock`
(no envía nada a Meta) y con `IDENTITY_MODE=secure`.

Para producción con Cloud API se necesita: Meta Business Manager verificado, número dedicado,
token de sistema y `WHATSAPP_VERIFY_TOKEN` propio. Ver `docs/04-costos-operacion.md`.

## Costo de referencia

1.000 conversaciones/mes × 6 mensajes ≈ **USD 159/mes (S/ 529)**, de los cuales USD 150 son de Meta
(tarifa Perú por mensaje entregado, vigente desde 01-oct-2026). Detalle y fuentes en
[`docs/04-costos-operacion.md`](docs/04-costos-operacion.md).

## Estado de los pendientes

- `PENDIENTE` · Accesos y esquema real de Q10.
- `PENDIENTE` · Meta Business Manager, número y método de pago de IDC.
- `PENDIENTE` · Tarifario, cronograma y TUPA oficiales.
- `PENDIENTE` · Política de privacidad y consentimiento (Ley 29733).
- `PENDIENTE` · Colaborador `andrehuapaya21@gmail.com`: la cuenta de GitHub no existe y la API solo
  invita por *username*.

## Equipo

Tadeo Lucas Fernando Omar · Poma Diaz Cesar Gustavo · Mescco Castro Fructuoso · Sucari Tapia Elvis Jair ·
Huapaya Huapaya Orlando Andre · Ticona Elias Jean Pier

Curso *Inteligencia artificial y machine learning* · Docente Ulises Elguera Gallo · VIII ciclo · 2026.
