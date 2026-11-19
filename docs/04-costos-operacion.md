# 04 · Costos de operación del chatbot

> **Fecha de consulta: 19-nov-2026.** Tarifas oficiales de Meta vigentes desde el **1-oct-2026**.
> Fuente: <https://developers.facebook.com/docs/whatsapp/pricing> y tarjeta pública <https://business.whatsapp.com/products/platform-pricing> (consulta directa del endpoint de precios para `market=PE`).
> Los precios de Meta cambian por calendario publicado; **reverificar antes de firmar**.

## 1. Resumen ejecutivo

1. Desde julio de 2025 Meta **no cobra por conversación: cobra por mensaje entregado**. En Perú, cada respuesta del bot cuesta **USD 0.030** (S/ 0.0998), sin importar la categoría de servicio.
2. Cada número tiene **1.000 mensajes de servicio gratis al mes** (≈ 125 conversaciones de 8 mensajes). Es una demo, no un plan.
3. El costo dominante es **cuántos mensajes envía el bot**, no el modelo de IA. Bajar de 8 a 4 mensajes por conversación **reduce el costo de Meta a la mitad**.
4. Escenario central (1.000 conversaciones/mes, 6 mensajes cada una): **≈ USD 159/mes (S/ 529)**, de los cuales USD 150 son de Meta.

## 2. Cómo cobra Meta (modelo vigente)

| Concepto | Regla |
|---|---|
| Dirección | Solo se cobra **empresa → usuario**. Los mensajes del usuario son gratis. |
| Unidad | Por **mensaje entregado**, no por conversación. Si no se entrega, no se cobra. |
| Categorías | Marketing · Utility · Authentication · **Service** · Meta Business Agent |
| Ventana de 24 h | Dentro de la ventana abierta por el usuario, la empresa responde con mensajes libres (categoría *service*). |
| Fuera de la ventana | Solo con **plantilla aprobada** (utility/marketing). No se puede responder libremente. |
| Free tier | **1.000 mensajes service/mes por número**, sin arrastre al mes siguiente. |
| Sin método de pago | Meta entrega el free tier y **deja de entregar** al superarlo. |
| Entrada gratis (FEP) | Mensajes dentro de 24 h de un anuncio *click-to-WhatsApp*: gratis. Un `wa.me` orgánico **no** cuenta. |

## 3. Tarifas para Perú (`market=PE`)

| Categoría | USD / mensaje | PEN / mensaje | Notas |
|---|---|---|---|
| **Service** (respuestas del bot) | **0.0300** | **0.0998** | Sin descuento por volumen |
| Utility (plantillas transaccionales) | 0.0300 | 0.0998 | Baja a 0.0285 desde 100k/mes |
| Authentication (OTP) | 0.0300 | 0.0998 | Baja a 0.0285 desde 120k/mes |
| Marketing (plantillas promocionales) | **0.0703** | **0.2339** | Sin descuento por volumen |
| Meta Business Agent (IA de Meta) | ~0.04–0.05 | ~0.13–0.17 | USD 2.00 / 1M tokens; ~20–25k tokens por mensaje |

> El tipo de cambio implícito de la tarjeta es **S/ 3.327 por USD**. Meta permite facturar en soles (PEN) desde abril de 2026 y **la moneda no se puede cambiar** después.

## 4. Modelo de costo

```
mensajes_servicio = conversaciones_mes × mensajes_por_conversacion
facturables       = max(0, mensajes_servicio − 1,000)
costo_meta_usd    = facturables × 0.030
costo_total_usd   = costo_meta_usd + línea + hosting + LLM + mantenimiento
```

**Supuestos:**
- Una conversación = un usuario que escribe y recibe respuestas dentro de la ventana de 24 h.
- `mensajes_por_conversacion` mide **solo salientes del bot** (lo que se cobra).
- No se incluyen campañas de marketing (se presupuestan aparte).
- LLM: el esqueleto usa recuperación determinista → **USD 0**. Si se añade un LLM en la nube se asume un tope conservador de **USD 0.015 por conversación**.

## 5. Escenarios (solo Meta, USD/mes)

| Conversaciones/mes | 4 msgs | 6 msgs | 8 msgs | 10 msgs |
|---|---|---|---|---|
| 300 (piloto) | 6 | 24 | 42 | 60 |
| **1.000 (operación normal)** | **90** | **150** | **210** | **270** |
| 3.000 (pico de admisión) | 330 | 510 | 690 | 870 |

En soles (tipo de cambio 3.327):

| Conversaciones/mes | 4 msgs | 6 msgs | 8 msgs | 10 msgs |
|---|---|---|---|---|
| 300 | S/ 20 | S/ 80 | S/ 140 | S/ 200 |
| 1.000 | S/ 299 | S/ 499 | S/ 699 | S/ 898 |
| 3.000 | S/ 1.098 | S/ 1.697 | S/ 2.296 | S/ 2.894 |

## 6. Costos que no son de Meta

| Rubro | Opción | Costo mensual | Comentario |
|---|---|---|---|
| Línea telefónica | Chip móvil corporativo | USD 7–11 (S/ 25–40) | Solo se usa para verificar el número |
| Hosting | PC/servidor propio | USD 0 | Requiere estar encendido 24/7; consumo eléctrico aparte |
| Hosting | VPS 2 vCPU / 4 GB | USD 12–24 | Recomendado para producción |
| LLM | Recuperación determinista (esqueleto) | USD 0 | Sin alucinaciones; suficiente para FAQ |
| LLM | API en la nube | ≤ USD 15 por 1.000 conv. | Tope conservador asumido |
| LLM | Local (Ollama, 8B) | USD 0 marginal | Exige GPU o 16 GB RAM; no aporta al MVP |
| Mantenimiento | 4 h/mes de contenido y monitoreo | Interno | Si se terceriza: PENDIENTE cotizar |
| Consola de tickets | Planilla/CSV o app mínima | USD 0 | Requisito de salida (F2) |

**Costos únicos:**

| Rubro | Costo | Nota |
|---|---|---|
| Chip + activación | S/ 10–30 | Número nuevo dedicado |
| Verificación de negocio Meta | USD 0 | Requiere RUC y documentación de IDC |
| Mini PC para 24/7 (si no hay equipo) | USD 250–400 | Alternativa al VPS |
| Hardware para LLM local (opcional) | USD 600–900 | **No recomendado** para el MVP |
| Política de privacidad (revisión legal) | PENDIENTE | Cotizar con abogado |

## 7. Total mensual estimado

| Escenario | Meta | Línea | Hosting | LLM | **Total** |
|---|---|---|---|---|---|
| Piloto 300 conv × 6 msgs | 24 | 9 | 0 (propio) | 0 | **USD 33 (S/ 110)** |
| **Operación 1.000 conv × 6 msgs** | **150** | **9** | **0 (propio)** | **0** | **USD 159 (S/ 529)** |
| Operación 1.000 conv × 6 msgs + VPS | 150 | 9 | 15 | 0 | USD 174 (S/ 579) |
| Pico 3.000 conv × 6 msgs | 510 | 9 | 15 | 0 | USD 534 (S/ 1.777) |

Si se habilita un LLM en la nube (tope USD 0.015/conv.), sumar USD 5 / 15 / 45 según el escenario.

Los **1.000 mensajes gratis** cubren entre 250 (4 msgs) y 100 (10 msgs) conversaciones. En cualquier escenario realista, el free tier se agota en la primera semana.

## 8. Qué mueve la aguja

| Palanca | Efecto |
|---|---|
| **Reducir mensajes por conversación** | De 8 a 4 mensajes: **−57 %** en 1.000 conv. Es la palanca principal. |
| Consolidar texto en un solo mensaje | Evita 2–3 burbujas por turno; mismo contenido, un solo cobro |
| Usar listas interactivas | Hasta 10 opciones en **un** mensaje |
| No enviar confirmaciones innecesarias | Cada «¡Listo!» cuesta S/ 0.0998 |
| No usar el agente de IA de Meta | ~USD 0.045/mensaje vs USD 0.03 + LLM propio ≈ USD 0.031 |
| Campañas de marketing | USD 0.0703 por mensaje: **2,3×** el costo de servicio. Presupuesto aparte |
| Anuncios click-to-WhatsApp | Ventana de 24 h gratis; solo si hay pauta |

## 9. Comparativa de conexión

### 9.1 App WhatsApp Business (gratis) vs API

| Criterio | App WhatsApp Business | WhatsApp Business Platform (Cloud API) |
|---|---|---|
| Costo de Meta | Gratis | Por mensaje entregado (tarifas §3) |
| Automatización | Solo respuestas rápidas y mensajes de ausencia | Bot completo, webhooks, base de datos, LLM |
| Conexión a sistemas | Ninguna | Total (HTTP/JSON) |
| Varios agentes | 1 teléfono + dispositivos vinculados | Ilimitados, vía consola propia |
| Catálogo/etiquetas | Sí, manual | Sí, programático |
| Requisitos | Cuenta de Facebook | Business Manager verificado + app + número |
| **¿Sirve para este proyecto?** | **No**: no puede consultar Q10 ni ejecutar un bot | **Sí** |

> La app gratuita es útil para atención manual, no para un chatbot conectado a una base de datos. El proyecto exige API.

### 9.2 Cloud API directo vs BSP

| Vía | Costo de plataforma | Control | Recomendación |
|---|---|---|---|
| **Cloud API directo** (app propia) | USD 0 de plataforma; solo tarifas Meta | Total | **Recomendado** si el equipo mantiene tokens y webhooks |
| BSP (360dialog, Gupshup, Twilio, Wati…) | Suscripción mensual + posible margen por mensaje | Medio | Solo si IDC exige soporte gestionado. **PENDIENTE cotizar** |

## 10. Riesgos de coste

- **Cambio de tarifas:** Meta actualizó precios el 1-oct-2026 (subió utility/authentication en Perú). Hay calendario de cambios publicado: revisar cada trimestre.
- **Moneda:** facturar en USD ata el presupuesto al tipo de cambio. Elegir **PEN** al crear la cuenta.
- **Sin método de pago:** el servicio se corta al superar el free tier.
- **Picos de admisión:** 3.000 conversaciones en un mes de campaña cuadruplican el costo. Se puede presupuestar por campaña.
- **Plantillas rechazadas:** un ticket fuera de horario que no se puede notificar deja al usuario sin respuesta.
- **Impuestos:** verificar tratamiento de IGV/facturación con contabilidad (PENDIENTE).

## 11. Recomendación

1. Arrancar con **Cloud API directo**, facturación en **PEN**, y el bot determinista (coste de IA = 0).
2. Diseñar los flujos con un **presupuesto de 4–6 mensajes por conversación**; es la diferencia entre S/ 299 y S/ 699 al mes.
3. Reservar **S/ 800/mes** para el piloto (incluye pico y contingencia del 15 %) y **S/ 2.000/mes** en campaña de admisión.
4. No comprar hardware para LLM local hasta validar que la recuperación determinista no basta.
