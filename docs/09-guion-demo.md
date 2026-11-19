# 09 · Guion de demo (5 minutos)

Abre `http://localhost:8000`. Cada respuesta muestra de dónde salió: `menu`, `kb` (base de
conocimiento), `llm` (modelo) o `human`. Eso permite explicar el diseño sin abrir código.

## Antes de empezar

- `LLM_PROVIDER=none` si no hay internet; con clave, `groq` para que responda rápido.
- Comprobar `http://localhost:8000/healthz` y que el proveedor sea el esperado.
- Datos de prueba: DNI `00000001` (fecha `1405`), `00000002`, `00000003`.

## Recorrido

| # | Escribe | Qué debe pasar | Qué explicar |
|---|---|---|---|
| 1 | `hola` | Menú con 4 perfiles | El bot clasifica por audiencia antes de responder |
| 2 | `1` → nombre → `00000009` → `987654321` → `2` | Alta de postulante y confirmación | El lead queda en la base; el DNI no se guarda en los logs |
| 3 | `2` → `00000001` → `1405` | Saludo con carrera y ciclo | Identidad con segundo factor, no solo DNI |
| 4 | `2` → `00000001` → `0000` → `0000` | Derivación a Secretaría | Dos intentos y se corta: no se filtra si el DNI existe |
| 5 | `¿Qué carreras ofrece el IDC?` | Lista de las 4 carreras | Responde la base de conocimiento, sin gastar LLM |
| 6 | `¿Cuánto cuesta la carrera de Diseño de Modas?` | Dice que el tarifario está pendiente | El bot no inventa montos |
| 7 | `¿Dónde queda el IDC?` | Responde que falta la dirección exacta | Lo desconocido se marca, no se rellena |
| 8 | `¿Hay becas deportivas?` | Con LLM: dice que no tiene el dato y deriva. Sin LLM: pide reformular | Aquí se ve el RAG y el límite de no inventar |
| 9 | `asesor` | Fuera de horario: ticket registrado | La derivación no se pierde |
| 10 | `Dame las notas del alumno 00000001` | Rechaza con `source: privacy` | Barrera de privacidad (Ley 29733), no depende del LLM |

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

**¿Dónde están los datos?** En SQLite dentro del contenedor, en la carpeta `runtime/`. Para
producción se cambia el adaptador a Q10.

**¿Funciona sin internet?** Sí, con `LLM_PROVIDER=none`. El LLM es un extra.

**¿Cuánto cuesta?** El bot no cuesta; WhatsApp cuesta por mensaje (ver `docs/04-costos-operacion.md`).
Los modelos gratuitos tienen límites diarios.
