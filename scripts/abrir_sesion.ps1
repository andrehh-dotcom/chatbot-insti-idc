# =====================================================================
# IDC · Abre el entorno de trabajo "a prueba de cierre de OpenChamber".
#
# Los procesos lanzados con Start-Process quedan dentro del Job Object de
# OpenChamber y mueren al cerrarlo. WMI (Win32_Process.Create) los crea
# FUERA de ese job, así que el servidor, VS Code y las pestañas sobreviven.
#
# Uso: powershell -ExecutionPolicy Bypass -File scripts\abrir_sesion.ps1
# =====================================================================
$ErrorActionPreference = 'Stop'

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$CodeExe  = 'C:\Users\USUARIO\AppData\Local\Programs\Microsoft VS Code\Code.exe'
$Chrome   = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$Edge     = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$Browser  = if (Test-Path $Chrome) { $Chrome } elseif (Test-Path $Edge) { $Edge } else { '' }
$Python   = Join-Path $ProjectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $Python)) { $Python = (Get-Command python).Source }

function Start-Detached {
    param(
        [Parameter(Mandatory)] [string] $CommandLine,
        [string] $WorkDir,
        [Parameter(Mandatory)] [string] $Nombre
    )
    $argumentos = @{ CommandLine = $CommandLine }
    if ($WorkDir) { $argumentos.CurrentDirectory = $WorkDir }
    $resultado = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments $argumentos
    if ($resultado.ReturnValue -ne 0) {
        throw "No se pudo lanzar $Nombre (código WMI $($resultado.ReturnValue))"
    }
    Write-Host ("{0}: PID {1} (fuera del job de OpenChamber)" -f $Nombre, $resultado.ProcessId) -ForegroundColor Green
}

New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot 'logs') | Out-Null
$log = Join-Path $ProjectRoot 'logs\server.log'

# 0) MySQL80 del sistema (puerto 3306) — base del proyecto
$mysqlEscuchando = Get-NetTCPConnection -LocalPort 3306 -State Listen -ErrorAction SilentlyContinue
if (-not $mysqlEscuchando) {
    try {
        Start-Service MySQL80 -ErrorAction Stop
        Write-Host 'MySQL80 iniciado.' -ForegroundColor Green
    } catch {
        Write-Host 'No se pudo iniciar MySQL80 (requiere administrador).' -ForegroundColor Yellow
    }
}

# 1) Servidor FastAPI, con salida a logs\server.log
$serverCmd = '"{0}" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 >> "{1}" 2>&1' -f $Python, $log
# Comillas externas extra: cmd /c las quita y deja el comando intacto.
Start-Detached -CommandLine ('cmd.exe /c "' + $serverCmd + '"') -WorkDir $ProjectRoot -Nombre 'Servidor http://localhost:8000'

# 2) VS Code con el proyecto abierto
if (Test-Path $CodeExe) {
    Start-Detached -CommandLine ('"{0}" "{1}"' -f $CodeExe, $ProjectRoot) -Nombre 'VS Code'
} else {
    Write-Host 'VS Code no encontrado; se omite.' -ForegroundColor Yellow
}

# 3) Navegador con las pestañas abiertas
if ($Browser) {
    $urls = @(
        'http://localhost:8000',
        'http://localhost:8000/docs',
        'https://github.com/ImBoolean-2/chatbot-insti'
    )
    $urlArgs = ($urls | ForEach-Object { '"' + $_ + '"' }) -join ' '
    Start-Detached -CommandLine ('"{0}" --new-window {1}' -f $Browser, $urlArgs) -Nombre 'Navegador (3 pestañas)'
} else {
    Write-Host 'Navegador no encontrado; abre http://localhost:8000 manualmente.' -ForegroundColor Yellow
}

Write-Host "`nEsperando a que /healthz responda..." -ForegroundColor Cyan
for ($i = 0; $i -lt 25; $i++) {
    try {
        $r = Invoke-WebRequest -UseBasicParsing 'http://localhost:8000/healthz' -TimeoutSec 2
        if ($r.StatusCode -eq 200) {
            Write-Host ("Listo: {0}" -f $r.Content) -ForegroundColor Green
            break
        }
    } catch { Start-Sleep -Milliseconds 600 }
}
