# =====================================================================
# IDC · Arranca la instancia MySQL DEDICADA del proyecto (puerto 3307).
# No toca el MySQL80 del sistema (puerto 3306).
# Se lanza con WMI para que sobreviva al cierre de OpenChamber.
# =====================================================================
$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Base = 'C:\Program Files\MySQL\MySQL Server 8.0'
$Data = Join-Path $ProjectRoot 'mysql-data'
$Log  = Join-Path $ProjectRoot 'logs\mysqld.log'

if (-not (Test-Path (Join-Path $Data 'ibdata1'))) {
    throw "Falta el directorio de datos en $Data. Ejecuta primero la inicialización."
}

$cmd = '"{0}\bin\mysqld.exe" --basedir="{0}" --datadir="{1}" --port=3307 --bind-address=127.0.0.1 --log-error="{2}"' -f $Base, $Data, $Log
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine     = $cmd
    CurrentDirectory = $Base
}
if ($r.ReturnValue -ne 0) { throw "No se pudo arrancar mysqld (WMI $($r.ReturnValue))" }
Write-Host ("MySQL dedicado: PID {0}, puerto 3307 (fuera del job de OpenChamber)" -f $r.ProcessId) -ForegroundColor Green

for ($i = 0; $i -lt 30; $i++) {
    $c = Get-NetTCPConnection -LocalPort 3307 -State Listen -ErrorAction SilentlyContinue
    if ($c) { Write-Host 'MySQL respondiendo en 127.0.0.1:3307' -ForegroundColor Green; break }
    Start-Sleep -Milliseconds 500
}
