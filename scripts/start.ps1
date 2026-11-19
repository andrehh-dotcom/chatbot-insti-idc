# Arranca el MVP en Windows 11 con Docker Desktop.
# Uso: powershell -ExecutionPolicy Bypass -File scripts/start.ps1
$ErrorActionPreference = "Stop"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "Docker no esta instalado. Instala Docker Desktop y vuelve a intentar." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Creado .env a partir de .env.example (modo sin LLM)." -ForegroundColor Yellow
}

Write-Host "Construyendo y levantando el contenedor..." -ForegroundColor Cyan
docker compose up --build -d
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Esperando a que responda /healthz..." -ForegroundColor Cyan
$ok = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $r = Invoke-WebRequest -UseBasicParsing "http://localhost:8000/healthz" -TimeoutSec 2
        if ($r.StatusCode -eq 200) { $ok = $true; break }
    } catch { Start-Sleep -Seconds 1 }
}
if (-not $ok) {
    Write-Host "No respondio. Revisa: docker compose logs chatbot" -ForegroundColor Red
    exit 1
}

Write-Host "Listo: http://localhost:8000" -ForegroundColor Green
Start-Process "http://localhost:8000"
