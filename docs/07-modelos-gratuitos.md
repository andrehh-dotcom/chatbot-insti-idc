# 07 · Opciones de modelo (gratis) para el MVP

El bot funciona **sin ningún modelo** por defecto (`LLM_PROVIDER=none`): menús, FAQ y reglas
deterministas, sin llamadas externas y sin costo. El LLM es una capa opcional que solo se usa
cuando la pregunta no coincide con la base de conocimiento.

El adaptador es **OpenAI-compatible**: un solo cliente (`app/llm.py`) sirve para todos los
proveedores cambiando tres variables de entorno. No hay SDKs propietarios ni dependencias extra.

## Resumen para elegir

| Proveedor | ¿Gratis sin tarjeta? | Modelo por defecto | Límite gratuito (verificado) | Ideal para |
|---|---|---|---|---|
| `none` | Sí (no usa red) | — | Sin límite | Demo offline, aula sin internet |
| `groq` | Sí, con cuenta | `openai/gpt-oss-120b` | 30 req/min · 1.000 req/día · 200K tokens/día | Demo rápida: responde en <1 s |
| `gemini` | Sí, con cuenta Google | `gemini-2.5-flash` | No publicado; se ve por proyecto en AI Studio | Mejor español y respuestas largas |
| `openrouter` | Sí, con cuenta | `openrouter/free` | 20 req/min · 50 req/día (<$10 en créditos) | Probar varios modelos gratis |
| `zen` | **No para API directa** (ver abajo) | `deepseek-v4.1-flash-free` | La API gratuita devolvió 429 en la prueba | Solo con clave propia de OpenCode |
| `custom` | Depende | el que definas | el del proveedor | Cualquier endpoint compatible |

> **Fecha de la verificación: 19-nov-2026.** Los planes gratuitos cambian sin aviso: si un
> modelo devuelve 404/429, revisa la consola del proveedor antes de tocar el código.

## Lo que se probó de OpenCode Zen

OpenCode Zen **sí** es compatible con OpenAI y expone su catálogo en
`https://opencode.ai/zen/v1/models` (respondió 200 y lista modelos con precio 0, por ejemplo
`deepseek-v4.1-flash-free` y `big-pickle`).

Pero al pedir una respuesta con el token público (`Authorization: Bearer public`), el servicio
respondió:

```json
{"type":"error","error":{"type":"FreeUsageLimitError",
 "message":"Free usage limit reached. Free models work in OpenCode (...); subscribe to OpenCode Go ..."}}
```

Conclusión honesta: **los modelos gratuitos de Zen están pensados para usarse dentro de OpenCode**,
no como API gratuita para terceros. Se puede configurar con una clave propia (o una suscripción Go),
pero no es la opción para una demo que deben correr otras personas.

## Configuración por proveedor

Copia `.env.example` a `.env` y deja una de estas combinaciones.

**Groq (recomendado para la demo):**
```env
LLM_PROVIDER=groq
LLM_API_KEY=gsk_...        # console.groq.com -> API Keys
```
Modelo: `openai/gpt-oss-120b`. Si Groq lo retira, cambia `LLM_MODEL` por otro vigente en su consola.

**Gemini:**
```env
LLM_PROVIDER=gemini
LLM_API_KEY=AIza...        # aistudio.google.com -> Get API key (no pide tarjeta)
```
Modelo: `gemini-2.5-flash`. Google anunció que el 1-dic-2026 las llamadas a `gemini-2.5-flash`
se redirigen a `gemini-3.5-flash-lite`; si aparece un 404, cambia `LLM_MODEL` a ese ID.

**OpenRouter:**
```env
LLM_PROVIDER=openrouter
LLM_API_KEY=sk-or-v1-...   # openrouter.ai/keys
```
Modelo: `openrouter/free` (enruta a un modelo gratuito) o `<modelo>:free`.

**OpenCode Zen (solo con clave propia):**
```env
LLM_PROVIDER=zen
LLM_API_KEY=...             # tu clave de OpenCode
```
Base: `https://opencode.ai/zen/v1`.

**Cualquier otro endpoint compatible:**
```env
LLM_PROVIDER=custom
LLM_BASE_URL=https://mi-servidor/v1
LLM_MODEL=mi-modelo
LLM_API_KEY=...
```

## Cómo funciona la decisión

1. El mensaje entra por el menú o por la base de conocimiento (determinista).
2. Si la mejor coincidencia de la KB supera el umbral (`KB_THRESHOLD`, 0.35), **no se llama al LLM**.
3. Si no, se envían a la KB las 3 entradas más parecidas + parámetros dinámicos como contexto.
4. El modelo debe responder **solo con ese contexto**; si no alcanza, ofrece derivar a humano.
5. Si el proveedor falla, hay un cortacircuitos de 60 s y el bot sigue respondiendo con el modo
   determinista. La demo nunca se queda muda.

## Privacidad (importante para IDC)

- La clave vive solo en el servidor (`.env`, ignorado por git). Nunca se envía al navegador.
- Al proveedor viajan **la pregunta y el contexto institucional**, no el DNI ni datos del alumno.
  El flujo de identificación no usa el LLM.
- Los planes gratuitos suelen usar los datos para mejorar sus productos (Gemini lo declara
  explícitamente). Para la demo, usa preguntas y datos sintéticos; no pegues información real
  de estudiantes.
- Si IDC exige que nada salga de su infraestructura, la única opción es un modelo local
  (`custom` apuntando a un servidor propio), que queda fuera de este MVP.

## Probar sin la interfaz

```bash
curl -s -X POST http://localhost:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"prueba","message":"¿Cuánto dura la carrera de Diseño de Modas?"}'
```

La respuesta incluye `"source"`: `kb` (determinista), `llm` (modelo), `menu`, `human` o `fallback`.
`/healthz` muestra el proveedor activo.
