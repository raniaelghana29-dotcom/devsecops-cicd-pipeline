# Script de vérification locale DevSecOps (Windows PowerShell)
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root "backend"

Write-Host "==> 1. Installation / vérification de l'environnement virtuel" -ForegroundColor Cyan
$VenvPython = Join-Path $Backend ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    python -m venv (Join-Path $Backend ".venv")
}
& $VenvPython -m pip install --quiet -r (Join-Path $Backend "requirements.txt") -r (Join-Path $Backend "requirements-dev.txt")

Write-Host "==> 2. Lint (Ruff)" -ForegroundColor Cyan
Push-Location $Backend
& $VenvPython -m ruff check app tests
if ($LASTEXITCODE -ne 0) { Pop-Location; exit $LASTEXITCODE }

Write-Host "==> 3. Tests unitaires & couverture (pytest)" -ForegroundColor Cyan
& $VenvPython -m pytest --cov=app --cov-report=term-missing --cov-fail-under=80
if ($LASTEXITCODE -ne 0) { Pop-Location; exit $LASTEXITCODE }

Write-Host "==> 4. SAST (Bandit)" -ForegroundColor Cyan
& $VenvPython -m bandit -r app -ll
if ($LASTEXITCODE -ne 0) { Pop-Location; exit $LASTEXITCODE }
Pop-Location

Write-Host "==> Vérifications locales terminées avec succès !" -ForegroundColor Green
