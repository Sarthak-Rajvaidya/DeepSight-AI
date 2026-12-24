# Run from the project root in PowerShell. Needs Python 3.12, Node 20.19+ and PostgreSQL.
$ErrorActionPreference = "Stop"
function Check { if ($LASTEXITCODE -ne 0) { throw "Previous command failed" } }
py -3.12 -m venv backend\.venv; Check
backend\.venv\Scripts\python -m pip install --upgrade pip; Check
backend\.venv\Scripts\python -m pip install -r backend\requirements.txt; Check
if (-not (Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
Push-Location frontend; npm ci; Check; Pop-Location
backend\.venv\Scripts\python scripts\download_models.py; Check
Write-Host "Next: create the database (see README), then run 'alembic upgrade head' in backend."
