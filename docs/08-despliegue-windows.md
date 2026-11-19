# 08 · Instalación en Windows 11 (Docker)

El MVP va en un contenedor: la misma imagen funciona en Windows 11, Linux o macOS sin instalar
Python, SQLite ni dependencias en el equipo. En Windows solo hace falta Docker Desktop.

## Requisitos

- Windows 11 de 64 bits (Home o Pro).
- Virtualización activada en la BIOS/UEFI.
- 8 GB de RAM recomendados (mínimo 4 GB).
- 5 GB de disco libre.
- Internet solo la primera vez (para construir la imagen y, si se usa, para el LLM).

## 1. Instalar Docker Desktop

1. Descarga Docker Desktop desde <https://www.docker.com/products/docker-desktop/>.
2. Durante la instalación, deja marcado **Use WSL 2 instead of Hyper-V**.
3. Reinicia si lo pide.
4. Si WSL no está instalado, abre PowerShell **como administrador** y ejecuta:

```powershell
wsl --install
wsl --update
```

5. Abre Docker Desktop y espera a que diga **Engine running**.

Comprueba en PowerShell:

```powershell
docker --version
docker compose version
```

## 2. Obtener el proyecto

Con Git:

```powershell
git clone https://github.com/ImBoolean-2/chatbot-insti.git
cd chatbot-insti
```

Sin Git: descarga el ZIP del repositorio, descomprímelo y abre PowerShell en esa carpeta.

## 3. Configurar (opcional)

Sin configuración, el bot arranca **sin LLM** y funciona offline. Para usar un modelo gratuito:

```powershell
Copy-Item .env.example .env
notepad .env
```

Dentro de `.env`, por ejemplo con Groq:

```env
LLM_PROVIDER=groq
LLM_API_KEY=gsk_tu_clave
```

Las opciones y sus límites están en `docs/07-modelos-gratuitos.md`.

## 4. Arrancar

```powershell
docker compose up --build -d
```

La primera vez tarda 2–4 minutos. Después:

```powershell
docker compose ps
docker compose logs -f chatbot
```

Abre <http://localhost:8000>. Debe aparecer el chat del MVP.

Atajo: `powershell -ExecutionPolicy Bypass -File scripts/start.ps1` crea el `.env` si falta,
levanta el contenedor y abre el navegador.

## 5. Usarlo desde otro dispositivo de la red

1. En el equipo anfitrión: `ipconfig` → apunta la IPv4 (por ejemplo `192.168.1.40`).
2. Permite el puerto en el Firewall de Windows (PowerShell como administrador):

```powershell
New-NetFirewallRule -DisplayName "Chatbot IDC MVP" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow
```

3. Desde el celular o laptop: `http://192.168.1.40:8000`.

Si no carga, comprueba que ambos equipos estén en la misma red y que el perfil de red sea
**Privada**, no Pública.

## 6. Operación diaria

| Acción | Comando |
|---|---|
| Ver registros | `docker compose logs -f chatbot` |
| Reiniciar | `docker compose restart chatbot` |
| Parar | `docker compose down` |
| Actualizar código | `git pull; docker compose up --build -d` |
| Cambiar `.env` | editar y `docker compose up -d --force-recreate` |
| Borrar la base y empezar de cero | `docker compose down -v` (elimina el volumen `idc-data`) |
| Respaldar la base | `docker compose cp chatbot:/app/runtime/idc.db .\respaldo-idc.db` |
| Ver leads y tickets | `docker compose exec chatbot python -c "import sqlite3;c=sqlite3.connect('/app/runtime/idc.db');print(c.execute('select id,dni,nombres,carrera_interes from leads').fetchall());print(c.execute('select id,area,ts from tickets').fetchall())"` |

La base SQLite vive en el volumen Docker `idc-data`, no en una carpeta del proyecto. Eso evita
problemas de permisos en Linux y sobrevive a reinicios y reconstrucciones de la imagen. Para verla o
respaldarla, usa los comandos de arriba.

Si prefieres tener el archivo a la vista, cambia el volumen por una carpeta y ejecuta el contenedor
con tu usuario; en Windows funciona, en Linux exige permisos de escritura sobre `runtime/`.

## 7. Probar sin navegador

```powershell
curl http://localhost:8000/healthz
curl -X POST http://localhost:8000/api/chat -H "Content-Type: application/json" -d "{\"session_id\":\"demo\",\"message\":\"carreras\"}"
```

## 8. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `docker: command not found` | Docker Desktop cerrado | Abrir Docker Desktop y esperar «Engine running» |
| `port is already allocated` | Puerto 8000 ocupado | Cambiar `ports: "8080:8000"` en `docker-compose.yml` |
| Error de WSL al arrancar | WSL desactualizado | `wsl --update` y reiniciar |
| La página no carga | Contenedor aún iniciando | `docker compose logs -f chatbot` |
| `401/429` del LLM | Clave inválida o cuota agotada | Revisar `docs/07-modelos-gratuitos.md`; bajar a `LLM_PROVIDER=none` |
| Cambié `.env` y no surte efecto | El contenedor conserva el entorno | `docker compose up -d --force-recreate` |
| La demo debe ser sin internet | El proveedor LLM necesita red | `LLM_PROVIDER=none`: todo el flujo determinista funciona |

## 9. Nota sobre el entorno controlado

La imagen fija Python 3.12, las dependencias y el usuario de ejecución; no usa rutas absolutas del
host. El mismo `docker-compose.yml` sirve en Linux. La CI del repositorio construye la imagen y
comprueba `/healthz` y `/api/chat` en cada push, así que una rotura de compatibilidad se detecta
antes de entregar.
