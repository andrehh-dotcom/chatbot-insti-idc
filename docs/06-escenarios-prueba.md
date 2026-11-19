# 06 · Escenarios de prueba y criterios de aceptación

> Estos son los casos que se prueban **antes** de conectar el número real. Los ocho primeros están automatizados en `tests/test_flow.py`.

## Matriz de escenarios

| # | Escenario | Entrada | Resultado esperado | Automatizado |
|---|---|---|---|---|
| E1 | Bienvenida | «hola» | Menú con 4 opciones, un solo mensaje | Sí |
| E2 | Alta de postulante | Opción 1 + nombre, DNI, teléfono, carrera | Lead guardado y confirmación | Sí |
| E3 | DNI mal formado | «1234567» | Rechazo y reintento (sin crear lead) | Sí |
| E4 | Estudiante válido | DNI del seed + fecha correcta | Saludo con carrera, menú del estudiante | Sí |
| E5 | Segundo factor fallido | DNI válido + fecha incorrecta ×2 | Derivación a Secretaría, sin filtrar datos | Sí |
| E6 | Fuera de horario | Consulta a las 23:00 | Ticket creado + «te contactamos el siguiente día hábil» | Sí |
| E7 | Fallback | Texto incomprensible ×2 | Ofrece Admisión / Secretaría | Sí |
| E8 | Consulta de carreras | «¿qué carreras tienen?» | Lista de las 4 carreras | Sí |
| E9 | Dato pendiente | «¿cuánto cuesta la carrera?» | No inventa: informa que el tarifario está en confirmación y deriva | Manual |
| E10 | DNI ajeno | DNI válido + fecha ajena | Respuesta neutra; no confirma ni niega existencia | Manual |
| E11 | PII en texto libre | «mi dni es 00000001 y debo 500» | Log con hash; el texto no se persiste en claro | Manual |
| E12 | Webhook de estado | Payload `statuses` de Meta | Se ignora sin error 500 | Manual |
| E13 | Mensaje duplicado | Mismo `message_id` dos veces | Se procesa una sola vez (idempotencia) | Manual |
| E14 | Rate limit | 30 mensajes en 1 minuto | Se frena y se responde una vez | Manual |

## Criterios de aceptación del piloto

| Métrica | Umbral | Cómo se mide |
|---|---|---|
| Contención | ≥ 60 % de conversaciones sin derivación | `logs.resultado = 'resuelto'` / total |
| Respuestas inventadas | **0** | Revisión manual de 50 respuestas |
| Latencia p95 | < 3 s | Tiempo entre webhook y envío |
| Caídas del webhook | < 1 % | Logs del servidor |
| Tickets sin dueño | 0 | Todos con área y fecha |
| Consentimiento | 100 % antes de pedir DNI | Registro de aceptación |
| Coste por conversación | ≤ S/ 0.80 | Factura de Meta / conversaciones |

## Qué se considera un fallo grave (bloquea el piloto)

1. El bot confirma o niega la existencia de un DNI sin segundo factor.
2. El bot entrega notas, deudas o situación académica sin autenticación.
3. El bot inventa montos, fechas o requisitos.
4. Un ticket se pierde sin registro.
5. Se guarda un DNI en claro en los logs.

## Procedimiento de prueba

```bash
make test                          # 8 escenarios automatizados
python scripts/simulate.py         # recorrido manual interactivo
python scripts/simulate.py --script # demo reproducible para la reunión
```

Para los escenarios manuales se usa una base temporal (`DB_PATH=/tmp/idc-test.db`) y datos sintéticos. **Nunca** datos reales de estudiantes.
