# ============================================
# Start Backend Server
# For Windows PowerShell
# ============================================
# Usage: .\scripts\start_backend.ps1

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "============================================"
Write-Host "  Starting Medical Chatbot Backend"
Write-Host "============================================"
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path ".venv")) {
    Write-Host "[ERROR] Virtual environment not found." -ForegroundColor Red
    Write-Host "Please run setup.ps1 first."
    exit 1
}

# Activate virtual environment
Write-Host "[INFO] Activating virtual environment..." -ForegroundColor Blue
& .\.venv\Scripts\Activate.ps1

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "[ERROR] .env file not found." -ForegroundColor Red
    Write-Host "Please copy .env.example to .env and configure it."
    exit 1
}

# Check for OpenAI API key
$envContent = Get-Content ".env" -Raw
if ($envContent -match "OPENAI_API_KEY=sk-your") {
    Write-Host "[ERROR] OPENAI_API_KEY not configured in .env" -ForegroundColor Red
    exit 1
}

# Get port (default 8000)
$PORT = if ($env:BACKEND_PORT) { $env:BACKEND_PORT } else { "8000" }

Write-Host "[SUCCESS] Starting server on http://localhost:$PORT" -ForegroundColor Green
Write-Host ""
Write-Host "API Endpoints:"
Write-Host "  - Health:    GET  http://localhost:$PORT/health"
Write-Host "  - Login:     POST http://localhost:$PORT/auth/login"
Write-Host "  - Chat:      POST http://localhost:$PORT/chat"
Write-Host "  - API Docs:  GET  http://localhost:$PORT/docs"
Write-Host ""
Write-Host "Press Ctrl+C to stop the server"
Write-Host ""

# Start the server
uvicorn backend.main:app --reload --host 0.0.0.0 --port $PORT
