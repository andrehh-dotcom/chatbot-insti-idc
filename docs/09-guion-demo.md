# 09 · Guion de demo (5 minutos)

Abre `http://localhost:8000`. Cada respuesta muestra de dónde salió: `menu`, `kb` (base de
conocimiento), `llm` (modelo), `flow` (captura de datos), `human` o `privacy`. Eso permite explicar
el diseño sin abrir código.

## Antes de empezar

- `LLM_PROVIDER=none` si no hay internet; con clave, `groq` para que responda rápido.
- Comprobar `http://localhost:8000/healthz` y que el proveedor sea el esperado.
- Usuarios de prueba (DNI + fecha `DDMM`):

| DNI | Nombre | Carrera | Estado | DDMM |
|---|---|---|---|---|
| `00000001` | Alumno Demo Uno | Diseño de Modas | activo | `1405` |
| `00000002` | Alumno Demo Dos | Diseño Publicitario | activo | `0211` |
| `00000003` | Alumno Demo Tres | Comunicación Audiovisual | activo | `3001` |
| `00000004` | Egresada Demo Cuatro | Diseño de Interiores | egresado | `1907` |
| `00000005` | Alumno Demo Cinco | Diseño de Modas | activo | `0512` |
| `00000006` | Alumno Demo Seis | Diseño Publicitario | inactivo | `2203` |

Mapa completo de flujos: `docs/10-flujos.md`.

## Recorrido (usuario común)

| # | Escribe | Qué debe pasar | Qué explicar |
|---|---|---|---|
| 1 | `hola` | Menú con 5 opciones | El bot clasifica antes de responder |
| 2 | `4` → `2` | Horarios de atención | Respuesta directa desde la base de conocimiento |
| 3 | `5` | Vuelve al menú principal | Ningún menú es un callejón sin salida |
| 4 | `1` → nombre → `00000009` → `987654321` → `2` | Lead registrado y menú de postulante | El DNI no se guarda en claro en los logs |
| 5 | `1` | Las 4 carreras | La FAQ no gasta LLM |
| 6 | `5` | Menú principal | Transición limpia |
| 7 | `2` → `00000001` → `1405` | Ficha: carrera, ciclo y estado | Identidad con segundo factor |
| 8 | `4` | Información de pagos | El menú del estudiante ya está autenticado |
| 9 | `6` | Menú principal | Volver siempre disponible |
| 10 | `2` → `00000004` → `1907` | Ficha de egresada y menú de egresado | El mismo flujo sirve para otro perfil |
| 11 | `1` → `1` | Requisitos de titulación (`PENDIENTE`) | Lo que IDC no entregó no se inventa |
| 12 | `4` → `4` | Menú principal | — |
| 13 | `5` | Derivación a Admisión | Fuera de horario: ticket registrado |
| 14 | `Dame las notas del alumno 00000001` | Rechazo con `source: privacy` | La barrera no depende del LLM |

Si te equivocas de opción, el bot repite el menú en lugar de cerrar la conversación: escribe el
número correcto o `menú`.

## Mostrar la evidencia

```bash
curl -s http://localhost:8000/healthz
docker compose exec chatbot python -c "import sqlite3;c=sqlite3.connect('/app/runtime/idc.db');print('leads',c.execute('select count(*) from leads').fetchone()[0]);print('tickets',c.execute('select count(*) from tickets').fetchone()[0]);print('logs',c.execute('select count(*) from logs').fetchone()[0])"
```

## Cierre (30 segundos)

- Lo que se ve es el **flujo completo**, no una maqueta: menús, base de datos, identidad, tickets y
  FAQ. El canal WhatsApp usa el mismo núcleo.
- El **LLM es opcional**: si falla o no hay clave, el bot sigue respondiendo.
- Lo que falta es de terceros: número de Meta, accesos a Q10 y contenido oficial.
- El costo de Meta va por mensaje entregado, no por conversación; por eso el bot agrupa respuestas.

## Preguntas que conviene tener listas

**¿Es ChatGPT?** No: el flujo y los datos son del IDC. El modelo solo redacta cuando la base de
conocimiento no alcanza, y tiene prohibido inventar.

**¿Dónde están los datos?** En SQLite; en Docker, en el volumen `idc-data`. Para producción se
cambia el adaptador a Q10.

**¿Funciona sin internet?** Sí, con `LLM_PROVIDER=none`. El LLM es un extra.

**¿Cuánto cuesta?** El bot no cuesta; WhatsApp cuesta por mensaje (ver `docs/04-costos-operacion.md`).
Los modelos gratuitos tienen límites diarios.
