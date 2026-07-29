$ErrorActionPreference = "Stop"

Write-Host "Ejecutando pipeline de Machine Learning..." -ForegroundColor Cyan

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$PythonPath = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $PythonPath)) {
    Write-Host "No se encontró el entorno virtual en:" -ForegroundColor Red
    Write-Host $PythonPath -ForegroundColor Red
    exit 1
}

& $PythonPath "src\run_pipeline.py"

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error durante la ejecución del pipeline." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Pipeline finalizado correctamente." -ForegroundColor Green
Write-Host "Dashboard disponible en:" -ForegroundColor Green
Write-Host "http://localhost:8000/dashboard/" -ForegroundColor Yellow
Write-Host ""
Write-Host "Presiona Ctrl+C para detener el servidor." -ForegroundColor Gray

& $PythonPath -m http.server 8000