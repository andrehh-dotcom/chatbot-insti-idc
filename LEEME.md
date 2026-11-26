# IDC Chatbot — entorno local (actualizado 2026-11-26)

## Estado actual

| Item | Estado |
|---|---|
| MySQL | **Tu MySQL80 del sistema**, puerto **3306**, contraseña de root reseteada |
| Base de datos | `idc_chatbot` con usuario propio `idc_chatbot` (clave en `.env`) |
| Datos cargados | 25 tasas TUPA (canal bancario completado), 12 trámites, 10 eventos, 4 carreras, 12 módulos, 15 contactos, 6 alumnos demo |
| Conocimiento del bot | 19 entradas con datos reales del prospecto/TUPA (antes casi todo era `PENDIENTE`) |
| Servidor | `http://localhost:8000` · `/healthz` → `"db":"mysql"` |
| Interfaz | Rediseñada: identidad IDC, menú de perfiles, botones clicables, panel lateral, sugerencias |
| Pestañas | Abiertas fuera del Job Object de OpenChamber (sobreviven al cierre) |
| IDE | VS Code abierto con el proyecto |
| Modo | Local / `mock` — sin WhatsApp Business todavía |
| Pruebas | **35 en verde** |

> La instancia dedicada antigua (puerto 3307) sigue levantada pero **ya no se usa**.

## Arranque en un solo comando

```powershell
powershell -ExecutionPolicy Bypass -File scripts\abrir_sesion.ps1
```

Levanta/verifica MySQL en 3306, arranca FastAPI, abre VS Code y abre el navegador
con tres pestañas (chat, `/docs` y el repo). Todo se lanza con WMI
(`Win32_Process.Create`) para salir del Job Object de OpenChamber.

## Base de datos

```powershell
# Ver tablas y cantidad de datos
& 'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe' --host=127.0.0.1 --port=3306 -u idc_chatbot -p idc_chatbot -e "SHOW TABLES;"
```

Tablas principales: `estudiantes`, `leads`, `logs`, `tickets`, `parametros`,
`tarifario_tupa`, `tramites_tupa`, `cronograma_anual`, `carreras_detalle`,
`modulos`, `contactos`.

Datos verificados que ya se rellenaron:

- **Cuenta oficial**: Banco de la Nación, Cta. Cte. N.° 00000288993 (las 25 tasas).
- **Requisitos**: FUT + comprobante de pago en las 25 tasas.
- **Cronograma 2026-I**: fechas del prospecto (febrero–abril).
- **Fichas de carrera**: códigos MINEDU, créditos, horas, turnos, títulos, talleres y vacantes.
- **Mallas curriculares**: 12 módulos con sus unidades didácticas (prospecto v6).
- **Directorio**: dirección, teléfonos, correos, web, horarios, licenciamiento y director general.

Lo que sigue `[PENDIENTE]` en el IDC: canales por tasa (Págalo.pe/Caja), plazos en días
hábiles de los 12 trámites, fechas de 2026-II, URLs de Q10/Bolsa Laboral/mallas,
padrón real de ~300 DNI y número para Meta Cloud API.

## Cambios en el código

- `app/db_mysql.py`: adaptador MySQL con interfaz sqlite3.
- `app/config.py`: carga `.env` (antes solo funcionaba con Docker).
- `app/rag.py`: sinónimos para preguntas como “¿dónde…?” o “¿cuánto…?”.
- `app/router.py` + `app/main.py`: los menús devuelven botones clicables.
- `data/kb.json`: 19 entradas con información real.
- `static/index.html`: interfaz nueva.
- `sql/schema_mysql.sql` + `sql/seed_mysql.sql`: esquema y datos MySQL.
- `scripts/setup_mysql.ps1`: prepara la BD (usa `-Port 3306` con `MYSQL_ROOT_PASSWORD`).

## Estructura

```
chatbot-insti/
├── app/            API, router, flujos, RAG, LLM y capa de datos
├── data/           esquema/seed SQLite (tests) + knowledge base
├── sql/            esquema/seed MySQL (TUPA 2026)
├── documentos/     Word, Excel, prospecto e imagen de referencia
├── scripts/        setup_mysql, start_mysql_local, abrir_sesión
├── static/         interfaz del chat
├── tests/          35 pruebas
└── logs/ y mysql-data/  (ignorados por git)
```

## Verificación

```powershell
Invoke-RestMethod http://localhost:8000/healthz
Invoke-RestMethod http://localhost:8000/docs
chatbot-insti\.venv\Scripts\python.exe -m pytest tests -q
```
