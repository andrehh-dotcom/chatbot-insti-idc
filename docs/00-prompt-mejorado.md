# 00 · Prompt mejorado y criterios de aceptación

> Este documento registra **cómo se transformó el pedido original** en una especificación ejecutable. Se aplicó tal cual: los entregables existen en este repositorio.

## Pedido original

> «Lee estos 2 documentos. La idea es construir un chatbot local para conectarlo posteriormente a una posible base de datos ya creada. Necesitamos consultas sobre la institución, sobre cuál es el alcance que quiere que llegue la aplicación. Tenemos que verificar costos de operación para el chatbot que será en WhatsApp usando una cuenta empresarial o API. Lee los documentos a detalle. Pasa por la skill del consejo el plan ya creado y detecta fallas o debilidades. Tenemos que presentar un avance presentable sobre el chatbot. Crea un repositorio en GitHub llamado `chatbot-insti` y agrega este correo como colaborador `andrehuapaya21@gmail.com`. Mejora este prompt de manera técnica y aplica.»

## Defectos del pedido original

| Defecto | Consecuencia | Corrección aplicada |
|---|---|---|
| «Lee los documentos» sin criterio de salida | Se leen y no se concluye nada | Exigir matriz requisito → decisión y lista de contradicciones |
| «Chatbot local» ambiguo | Se confunde con autoalojar WhatsApp (imposible) | Definir: app y datos propios, Meta solo como transporte |
| «Posible base de datos ya creada» sin esquema | Se diseña sobre supuestos | Adaptador con seed hoy; contrato de integración PENDIENTE |
| «Cuál es el alcance» sin destinatario | Preguntas sueltas | Cuestionario para IDC, con respuesta por defecto |
| «Verificar costos» sin unidad ni fecha | Cifras inventadas o caducadas | Tarifas oficiales por mensaje, mercado PE, fecha y fuente |
| «Pasa por la skill del consejo» | Podría quedarse en opiniones | Protocolo Defensor/Fiscal/Juez con severidad y mitigación |
| «Avance presentable» sin formato | PDF bonito sin sustancia | 1 página ejecutiva + anexos verificables |
| «Crea repo y agrega colaborador» | La API solo acepta *username* | Repo creado; alta pendiente porque la cuenta no existe |
| «Mejora el prompt y aplica» | Mejora teórica sin ejecución | Este documento + entregables reales |

## Especificación resultante (v1.0)

**Objetivo:** convertir dos PDFs en un paquete de arranque ejecutable y presentable para el chatbot de WhatsApp del IDC.

| # | Entregable | Criterio de aceptación | Archivo |
|---|---|---|---|
| D1 | Diagnóstico de documentos | Cada hallazgo cita lámina o sección | `01-diagnostico-documentos.md` |
| D2 | Dictamen del Consejo | Fallas P0/P1/P2 con mitigación concreta | `02-dictamen-consejo.md` |
| D3 | Alcance institucional | Cada pregunta con respuesta por defecto | `03-cuestionario-idc.md` |
| D4 | Costos de operación | 3 escenarios, tarifa oficial con fecha y fuente | `04-costos-operacion.md` |
| D5 | Repo + esqueleto local | Arranca y responde sin credenciales de Meta | `app/`, `scripts/`, `tests/` |
| D6 | Avance presentable | Una página ejecutiva + anexos | `05-avance-ejecutivo.md` |

**Restricciones:**
- No inventar datos del IDC: lo desconocido se marca `PENDIENTE`.
- No cerrar stack sin dictamen del Consejo.
- Costos solo con fuente pública y fecha de consulta.
- Todo dato personal, seudonimizado o fuera del repositorio.

## Criterios de verificación usados

```bash
pytest -q                                   # flujos críticos en verde
python scripts/simulate.py --script         # conversación completa sin Meta
curl "http://127.0.0.1:8000/webhook?...&hub.challenge=ping"   # devuelve ping
```
