$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $project
$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCommand) { throw 'Python 3.11 or newer is required and was not found on PATH.' }
if (-not (Test-Path '.venv')) { & $pythonCommand.Source -m venv .venv; if ($LASTEXITCODE -ne 0) { throw 'Could not create the virtual environment.' } }
$python = Join-Path $project '.venv\Scripts\python.exe'
& $python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'Could not upgrade pip.' }
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
Push-Location (Join-Path $project 'frontend')
npm install
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Frontend dependency installation failed.' }
npm run build
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Frontend build failed.' }
Pop-Location
Write-Host "Setup complete. Add your Gemini API key to $project\.env, then run .\run.ps1"

