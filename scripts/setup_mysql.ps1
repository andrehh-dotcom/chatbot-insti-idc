# =====================================================================
# IDC · Prepara MySQL 8.0 para el chatbot (ejecutar UNA vez)
# Por defecto usa la instancia DEDICADA del proyecto (puerto 3307, root sin
# clave). Si prefieres tu MySQL80 del sistema, pasa -Port 3306 y define
# MYSQL_ROOT_PASSWORD en el entorno (nunca en la línea de comandos).
#   powershell -ExecutionPolicy Bypass -File scripts\setup_mysql.ps1
# =====================================================================
param(
    [int] $Port = 3307
)
$ErrorActionPreference = 'Stop'

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$SqlDir = Join-Path $ProjectRoot 'sql'
$MysqlExe = 'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe'

if (-not (Test-Path $MysqlExe)) { throw "No se encontró mysql.exe en $MysqlExe" }

if ($env:MYSQL_ROOT_PASSWORD) {
    $env:MYSQL_PWD = $env:MYSQL_ROOT_PASSWORD
} else {
    Remove-Item Env:MYSQL_PWD -ErrorAction SilentlyContinue
}
$base = @('--host=127.0.0.1', "--port=$Port", '--user=root', '--default-character-set=utf8mb4')

$OutputEncoding = [System.Text.UTF8Encoding]::new($false)

function Invoke-SqlFile([string]$archivo) {
    Write-Host "Aplicando $archivo ..." -ForegroundColor Cyan
    # 'source' hace que mysql lea el archivo directamente: evita que PowerShell
    # convierta los acentos a '?' al redirigir por stdout.
    $ruta = (Join-Path $SqlDir $archivo).Replace('\', '/')
    & $MysqlExe @base "--execute=source $ruta"
    if ($LASTEXITCODE -ne 0) { throw "Error al aplicar $archivo (exit $LASTEXITCODE)" }
}

Invoke-SqlFile 'schema_mysql.sql'
Invoke-SqlFile 'seed_mysql.sql'

# Usuario exclusivo de la aplicación, con contraseña aleatoria local.
$alfabeto = @()
$alfabeto += 48..57; $alfabeto += 65..90; $alfabeto += 97..122
$appPass = -join ($alfabeto | Get-Random -Count 22 | ForEach-Object { [char]$_ })
$sqlUser = @"
CREATE USER IF NOT EXISTS 'idc_chatbot'@'localhost' IDENTIFIED BY '$appPass';
ALTER USER 'idc_chatbot'@'localhost' IDENTIFIED BY '$appPass';
GRANT ALL PRIVILEGES ON idc_chatbot.* TO 'idc_chatbot'@'localhost';
FLUSH PRIVILEGES;
"@
$sqlUser | & $MysqlExe @base
if ($LASTEXITCODE -ne 0) { throw "Error al crear el usuario de la aplicación" }

# Escritura del .env con el DSN resultante.
$envFile = Join-Path $ProjectRoot '.env'
$dsn = "mysql://idc_chatbot:$appPass@127.0.0.1:$Port/idc_chatbot"
$contenido = @"
# Generado por scripts/setup_mysql.ps1 — NO subir al repositorio
WHATSAPP_MODE=mock
WHATSAPP_VERIFY_TOKEN=idc-demo
DB_BACKEND=mysql
DB_DSN=$dsn
DB_PATH=./data/idc.db
IDENTITY_MODE=secure
TZ=America/Lima
STUDENT_SOURCE=sqlite
EXTERNAL_DB_DSN=
KB_THRESHOLD=0.35
LLM_PROVIDER=none
LLM_API_KEY=
LLM_MODEL=
LLM_BASE_URL=
LLM_TIMEOUT=20
LLM_MAX_TOKENS=220
LLM_TEMPERATURE=0.2
"@
[System.IO.File]::WriteAllText($envFile, $contenido, [System.Text.UTF8Encoding]::new($false))

# Verificación rápida de lo cargado.
$verify = @"
USE idc_chatbot;
SELECT 'estudiantes' AS tabla, COUNT(*) AS filas FROM estudiantes
UNION ALL SELECT 'tarifario_tupa', COUNT(*) FROM tarifario_tupa
UNION ALL SELECT 'tramites_tupa', COUNT(*) FROM tramites_tupa
UNION ALL SELECT 'cronograma_anual', COUNT(*) FROM cronograma_anual
UNION ALL SELECT 'parametros', COUNT(*) FROM parametros;
"@
Write-Host "`nVerificación:" -ForegroundColor Cyan
$verify | & $MysqlExe @base --table

Remove-Item Env:MYSQL_PWD -ErrorAction SilentlyContinue
Write-Host "`nListo. .env actualizado con DB_DSN." -ForegroundColor Green
