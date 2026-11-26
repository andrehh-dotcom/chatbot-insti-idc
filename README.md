# chatbot-insti · Chatbot WhatsApp IDC

MVP funcional del asistente conversacional del **Instituto de Diseño y Comunicación (IDC)**, Lima, Perú.
Atiende postulantes, estudiantes, egresados y consultas generales; captura leads, responde FAQ,
valida identidad y deriva a atención humana.

> **Estado:** MVP ejecutable en un contenedor, con chat web para demostrarlo y webhook de WhatsApp listo.
> El modelo de lenguaje es **opcional y remoto**: el bot funciona sin él y sin internet.
> Lo que depende de terceros (Meta, Q10, tarifario) está marcado `PENDIENTE`.

> **Entorno local actual:** la base es el **MySQL80 del sistema** (puerto 3306), con las
> 25 tasas TUPA, 12 trámites, mallas curriculares y directorio institucional cargados.
> Ver [`LEEME.md`](LEEME.md) para el arranque de un solo comando, la nueva interfaz y el
> arreglo de las pestañas que se cerraban.

## Demo en 3 comandos

Con Docker (Windows 11, Linux o macOS):

```bash
docker compose up --build -d
# abrir http://localhost:8000
```

Sin Docker, con Python 3.11+:

```bash
make install
make run        # http://127.0.0.1:8000
make sim        # conversación por consola, sin navegador
make test       # pruebas
```

La primera vez que se construye la imagen tarda 2–4 minutos. Después arranca en segundos.

## Qué hace hoy

| Capacidad | Estado |
|---|---|
| Chat web de prueba en `/` | Funcional |
| Webhook de WhatsApp Cloud API (mock por defecto) | Funcional; falta número de Meta |
| Menú por perfil con submenús y retorno | Funcional (4 flujos) |
| Usuarios demo para probar identidad (6) | Funcional |
| Captura de leads en SQLite | Funcional |
| Identidad con DNI + fecha de nacimiento (DDMM) | Funcional, 2 intentos |
| FAQ institucional determinista (12 entradas) | Funcional |
| Respuestas abiertas con LLM + contexto (RAG) | Opcional, con clave gratuita |
| Derivación por horario y tickets | Funcional |
| Logs seudonimizados (hash de DNI) | Funcional |
| Consola de atención humana | `PENDIENTE` |
| Conexión real a Q10 | `PENDIENTE` (adaptador listo) |

## Modelo de lenguaje: opciones gratuitas

El bot no depende de un modelo para funcionar. Si se configura uno, solo se usa cuando la base de
conocimiento no alcanza, con las 3 entradas más parecidas como contexto.

| Proveedor | Coste | Modelo por defecto | Límite gratuito | Recomendación |
|---|---|---|---|---|
| `none` | $0 | — | Sin límite | Demo offline |
| `groq` | Gratis con cuenta | `openai/gpt-oss-120b` | 30 req/min · 1.000/día | **Mejor para la demo** (rápido) |
| `gemini` | Gratis con cuenta Google | `gemini-2.5-flash` | Se ve por proyecto en AI Studio | Mejor español |
| `openrouter` | Gratis con cuenta | `openrouter/free` | 20 req/min · 50/día | Probar modelos |
| `zen` | Con clave propia | `deepseek-v4.1-flash-free` | La API gratuita devolvió 429 | Solo con tu clave |
| `custom` | Depende | el que definas | — | Otro endpoint compatible |

Detalle, límites verificados y configuración exacta: [`docs/07-modelos-gratuitos.md`](docs/07-modelos-gratuitos.md).

**Lo que se comprobó de OpenCode Zen (19-nov-2026):** el catálogo responde y es compatible con OpenAI,
pero la inferencia gratuita por API devuelve `429 FreeUsageLimitError`; los modelos gratis están
pensados para usarse dentro de OpenCode. No es la vía para una demo de terceros.

## Windows 11

Guía completa: [`docs/08-despliegue-windows.md`](docs/08-despliegue-windows.md).

Resumen:

```powershell
Copy-Item .env.example .env   # opcional
docker compose up --build -d
Start-Process http://localhost:8000
```

O `powershell -ExecutionPolicy Bypass -File scripts/start.ps1`.

Para usarlo desde un celular en la misma red: `http://IP_DEL_EQUIPO:8000` (ver guía y regla de firewall).

## Arquitectura

```
Navegador / WhatsApp
        │
        ▼
┌──────────────────────────────┐
│ app/main.py (FastAPI)        │  /  · /api/chat · /webhook · /healthz
└──────────────┬───────────────┘
               ▼
┌──────────────────────────────┐     ┌─────────────────────────┐
│ app/router.py                │────▶│ app/rag.py              │
│ menús + estados por sesión   │     │ FAQ determinista        │
└───────┬──────────────┬───────┘     └─────────────────────────┘
        │              │
        ▼              ▼
┌───────────────┐  ┌──────────────────────────┐
│ app/flows.py  │  │ app/repositories.py      │
│ leads, DNI,   │  │ SQLite (seed) │ Q10      │
│ tickets       │  └──────────────────────────┘
└───────────────┘
        │ (solo si la KB no alcanza)
        ▼
┌──────────────────────────────┐
│ app/assistant.py → app/llm.py│  Gemini · Groq · OpenRouter · Zen · custom
└──────────────────────────────┘
```

## Endpoints

| Método | Ruta | Uso |
|---|---|---|
| `GET` | `/` | Chat de prueba (HTML) |
| `POST` | `/api/chat` | `{"session_id","message"}` → `{"reply","source","provider","buttons"}` |
| `GET` | `/webhook` | Verificación de Meta (`hub.challenge`) |
| `POST` | `/webhook` | Mensajes de WhatsApp Cloud API |
| `GET` | `/healthz` | Estado, modo, proveedor LLM y zona horaria |

`source` indica de dónde salió la respuesta: `menu`, `kb`, `llm`, `flow`, `human`, `privacy` o `fallback`.

## Configuración

Copia `.env.example` a `.env`. Sin `.env`, todo funciona en modo determinista (`LLM_PROVIDER=none`).

```env
LLM_PROVIDER=groq
LLM_API_KEY=gsk_...
# LLM_MODEL=openai/gpt-oss-120b   # opcional
```

La clave vive solo en el servidor. No se envía al navegador ni se escribe en los logs.

## Estructura

```
app/            API, router, flujos, datos, RAG y capa LLM
static/         chat de prueba (HTML sin dependencias)
data/           esquema, seed sintético y base de conocimiento
scripts/        simulador de consola y arranque en Windows
tests/          pruebas de flujos, LLM y API
docs/           diagnóstico, consejo, alcance, costos, modelos y despliegue
Dockerfile · docker-compose.yml · .github/workflows/ci.yml
```

## Pruebas y verificación

```bash
make test                       # 8 flujos + LLM + API
python scripts/simulate.py --script
docker compose exec chatbot python -c "import urllib.request;print(urllib.request.urlopen('http://127.0.0.1:8000/healthz').read())"
```

La CI construye la imagen y comprueba `/healthz` y `/api/chat` en cada push.

## Costo

El bot no cuesta por sí mismo. WhatsApp cobra **por mensaje entregado**: en Perú, USD 0.030
(S/ 0.0998), con 1.000 mensajes de servicio gratis al mes. Con 1.000 conversaciones y 6 mensajes:
≈ **S/ 529/mes**. Modelo completo y fuentes en [`docs/04-costos-operacion.md`](docs/04-costos-operacion.md).

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/01-diagnostico-documentos.md`](docs/01-diagnostico-documentos.md) | Requisitos, contradicciones y huecos de los dos PDFs |
| [`docs/02-dictamen-consejo.md`](docs/02-dictamen-consejo.md) | Auditoría con 10 hallazgos priorizados |
| [`docs/03-cuestionario-idc.md`](docs/03-cuestionario-idc.md) | 33 preguntas para cerrar el alcance |
| [`docs/04-costos-operacion.md`](docs/04-costos-operacion.md) | Costos oficiales de WhatsApp en Perú |
| [`docs/05-avance-ejecutivo.md`](docs/05-avance-ejecutivo.md) | Resumen de una página |
| [`docs/06-escenarios-prueba.md`](docs/06-escenarios-prueba.md) | Casos de prueba y criterios |
| [`docs/07-modelos-gratuitos.md`](docs/07-modelos-gratuitos.md) | Proveedores, límites y privacidad |
| [`docs/08-despliegue-windows.md`](docs/08-despliegue-windows.md) | Instalación en Windows 11 |
| [`docs/09-guion-demo.md`](docs/09-guion-demo.md) | Guion de la demo de 5 minutos |
| [`docs/10-flujos.md`](docs/10-flujos.md) | Mapa de flujos y usuarios de prueba |

## Pendientes

- `PENDIENTE` · Número de WhatsApp, Meta Business Manager y método de pago.
- `PENDIENTE` · Accesos y esquema real de Q10.
- `PENDIENTE` · Tarifario, cronograma y TUPA oficiales.
- `PENDIENTE` · Política de privacidad y consentimiento (Ley 29733).
- `PENDIENTE` · Consola de tickets con dueño y plazo.
- `PENDIENTE` · Alta del colaborador de GitHub (la cuenta indicada no existe).

## Equipo

Tadeo Lucas Fernando Omar · Poma Diaz Cesar Gustavo · Mescco Castro Fructuoso · Sucari Tapia Elvis Jair ·
Huapaya Huapaya Orlando Andre · Ticona Elias Jean Pier

Curso *Inteligencia artificial y machine learning* · Docente Ulises Elguera Gallo · VIII ciclo · 2026.
