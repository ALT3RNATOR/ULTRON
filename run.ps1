$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $project
$python = Join-Path $project '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Virtual environment missing. Run .\setup.ps1 first.' }
if (-not (Test-Path '.env')) { throw 'Create .env and set GEMINI_API_KEY.' }
& $python -m backend.run

