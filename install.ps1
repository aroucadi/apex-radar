# Apex Radar — One-Line Windows PowerShell Installer
# Usage: iwr -useb https://raw.githubusercontent.com/aroucadi/apex-radar/main/install.ps1 | iex

$ErrorActionPreference = "Stop"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "⚡ Apex Radar — One-Line Windows Installer" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Check Python
$pythonCmd = Get-Command py, python3, python -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $pythonCmd) {
    Write-Error "Python 3 is required. Please install Python 3.10+ from python.org."
    exit 1
}

Write-Host "✓ Found Python: $($pythonCmd.Source)" -ForegroundColor Green

# 2. Target Directory
$targetDir = Join-Path $HOME ".apex-radar"
if (Test-Path $targetDir) {
    Write-Host "Updating existing installation in $targetDir..." -ForegroundColor Yellow
    Set-Location $targetDir
    git pull --quiet
} else {
    Write-Host "Cloning Apex Radar into $targetDir..." -ForegroundColor Cyan
    git clone --depth 1 https://github.com/aroucadi/apex-radar.git $targetDir
    Set-Location $targetDir
}

# 3. Virtual Environment
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    & $pythonCmd.Source -m venv .venv
}

$venvPython = Join-Path $targetDir ".venv\Scripts\python.exe"
Write-Host "Installing dependencies..." -ForegroundColor Cyan
& $venvPython -m pip install --upgrade pip --quiet
& $venvPython -m pip install -e . --quiet

# 4. Copy environment if missing
if (-not (Test-Path ".env") -and (Test-Path ".env.example")) {
    Copy-Item ".env.example" ".env"
}

Write-Host "==========================================================" -ForegroundColor Green
Write-Host "✓ Installation complete!" -ForegroundColor Green
Write-Host "To start Apex Radar:" -ForegroundColor White
Write-Host "  cd $targetDir" -ForegroundColor Yellow
Write-Host "  .venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host "  python quickstart.py" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Green
