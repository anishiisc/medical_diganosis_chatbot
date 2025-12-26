# ============================================
# Start Frontend Server
# For Windows PowerShell
# ============================================
# Usage: .\scripts\start_frontend.ps1

$ErrorActionPreference = "Stop"

$PROJECT_DIR = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$FRONTEND_DIR = Join-Path $PROJECT_DIR "frontend"
$PORT = if ($env:FRONTEND_PORT) { $env:FRONTEND_PORT } else { "3000" }

Write-Host ""
Write-Host "============================================"
Write-Host "  Starting Medical Chatbot Frontend"
Write-Host "============================================"
Write-Host ""

# Check Node.js
Write-Host "[INFO] Checking Node.js..." -ForegroundColor Blue

$nodeVersion = node -v 2>$null
if (-not $nodeVersion) {
    Write-Host "[ERROR] Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

Write-Host "[SUCCESS] Node.js $nodeVersion OK" -ForegroundColor Green

# Check frontend directory
if (-not (Test-Path $FRONTEND_DIR)) {
    Write-Host "[ERROR] Frontend directory not found: $FRONTEND_DIR" -ForegroundColor Red
    exit 1
}

Set-Location $FRONTEND_DIR
Write-Host "[INFO] Frontend directory: $FRONTEND_DIR" -ForegroundColor Blue

# Check/Install dependencies
Write-Host "[INFO] Checking dependencies..." -ForegroundColor Blue

if (-not (Test-Path "node_modules")) {
    Write-Host "[WARNING] node_modules not found. Installing dependencies..." -ForegroundColor Yellow
    npm install
    Write-Host "[SUCCESS] Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "[SUCCESS] Dependencies OK" -ForegroundColor Green
}

# Create .env.local if missing
if (-not (Test-Path ".env.local")) {
    if (Test-Path ".env.local.example") {
        Write-Host "[WARNING] Creating .env.local from example..." -ForegroundColor Yellow
        Copy-Item ".env.local.example" ".env.local"
        Write-Host "[SUCCESS] .env.local created" -ForegroundColor Green
    }
}

# Check backend status
Write-Host "[INFO] Checking backend status..." -ForegroundColor Blue

try {
    $null = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 2
    Write-Host "[SUCCESS] Backend is running on port 8000" -ForegroundColor Green
} catch {
    Write-Host "[WARNING] Backend not detected on port 8000" -ForegroundColor Yellow
    Write-Host "[WARNING] Make sure to start the backend first: .\scripts\start_backend.ps1" -ForegroundColor Yellow
}

# Start the server
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  Frontend Ready!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Application URL: http://localhost:$PORT"
Write-Host ""
Write-Host "  Login Credentials:"
Write-Host "    Username: admin"
Write-Host "    Password: medical123"
Write-Host ""
Write-Host "  Press Ctrl+C to stop the server"
Write-Host ""
Write-Host "============================================"
Write-Host ""

npm run dev
