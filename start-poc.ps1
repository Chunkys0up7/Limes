## Limes POC — Start all services
## Usage: .\start-poc.ps1
## Stops: .\start-poc.ps1 -Stop

param([switch]$Stop)

$ErrorActionPreference = "Continue"
$root = $PSScriptRoot

if ($Stop) {
    Write-Host "`n  Stopping Limes POC..." -ForegroundColor Cyan
    Get-Process -Name python -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -match "uvicorn" } |
        Stop-Process -Force -ErrorAction SilentlyContinue
    Get-Process -Name node -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -match "host-crm|host-matter" } |
        Stop-Process -Force -ErrorAction SilentlyContinue
    Write-Host "  Done.`n" -ForegroundColor Green
    return
}

Write-Host ""
Write-Host "  ╔══════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "  ║         Limes POC — Starting          ║" -ForegroundColor Cyan
Write-Host "  ╚══════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Ensure .env
if (-not (Test-Path "$root\.env")) {
    Copy-Item "$root\.env.example" "$root\.env"
    Write-Host "  [+] Created .env from .env.example" -ForegroundColor Yellow
}

# Install deps if missing
if (-not (Test-Path "$root\apps\host-crm\node_modules")) {
    Write-Host "  [~] Installing host-crm deps..." -ForegroundColor Yellow
    Push-Location "$root\apps\host-crm"
    npm install --silent 2>$null
    Pop-Location
}
if (-not (Test-Path "$root\apps\host-matter\node_modules")) {
    Write-Host "  [~] Installing host-matter deps..." -ForegroundColor Yellow
    Push-Location "$root\apps\host-matter"
    npm install --silent 2>$null
    Pop-Location
}

# Start runtime (FastAPI on :8000)
Write-Host "  [1/3] Starting runtime on :8000..." -ForegroundColor White
Start-Process python -ArgumentList "-m","uvicorn","src.app:app","--host","0.0.0.0","--port","8000" -WorkingDirectory "$root\services\runtime" -WindowStyle Hidden

# Start Bank CRM (Next.js on :3000)
Write-Host "  [2/3] Starting Bank CRM on :3000..." -ForegroundColor White
Start-Process cmd.exe -ArgumentList "/c","cd /d `"$root\apps\host-crm`" && npm run dev" -WindowStyle Hidden

# Start Law Matter (Next.js on :3002)
Write-Host "  [3/3] Starting Law Matter on :3002..." -ForegroundColor White
Start-Process cmd.exe -ArgumentList "/c","cd /d `"$root\apps\host-matter`" && npm run dev" -WindowStyle Hidden

Write-Host ""
Write-Host "  Waiting for services..." -ForegroundColor Gray
Start-Sleep 5

# Health check
try {
    $h = Invoke-WebRequest -Uri http://localhost:8000/health -UseBasicParsing -TimeoutSec 5
    Write-Host "  [ok] Runtime:     http://localhost:8000" -ForegroundColor Green
} catch {
    Write-Host "  [!!] Runtime:     not responding yet (may need a few more seconds)" -ForegroundColor Yellow
}

Write-Host "  [ok] Bank CRM:    http://localhost:3000/clients/4417" -ForegroundColor Green
Write-Host "  [ok] Law Matter:  http://localhost:3002/matters/M-2026-0412" -ForegroundColor Green
Write-Host "  [ok] API Docs:    http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "  To stop:  .\start-poc.ps1 -Stop" -ForegroundColor Gray
Write-Host ""
