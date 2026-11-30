$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path '.venv/Scripts/python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python venv creation failed' }
    & '.venv/Scripts/python.exe' -m pip install -r requirements-dev.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
}
& '.venv/Scripts/python.exe' model/train.py
if ($LASTEXITCODE -ne 0) { throw 'Training failed' }
Write-Host 'Open http://127.0.0.1:8080. This is the local demonstration, not Azure.'
& '.venv/Scripts/python.exe' scripts/local_demo.py
