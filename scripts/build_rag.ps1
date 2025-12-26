# ============================================
# Build RAG Database Script
# For Windows PowerShell
# ============================================
# Usage: .\scripts\build_rag.ps1

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "============================================"
Write-Host "  Build RAG Database"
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
    Write-Host "Please copy .env.example to .env and add your OPENAI_API_KEY"
    exit 1
}

# Check for OpenAI API key
$envContent = Get-Content ".env" -Raw
if ($envContent -match "OPENAI_API_KEY=sk-your") {
    Write-Host "[ERROR] OPENAI_API_KEY not configured in .env" -ForegroundColor Red
    Write-Host "Please edit .env and add your actual OpenAI API key."
    exit 1
}

# Check pdfs directory
if (-not (Test-Path "pdfs")) {
    Write-Host "[WARNING] Creating pdfs\ directory..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Path "pdfs" -Force | Out-Null
}

# Check for PDF files
$pdfCount = (Get-ChildItem -Path "pdfs" -Filter "*.pdf" -ErrorAction SilentlyContinue | Measure-Object).Count
if ($pdfCount -eq 0) {
    Write-Host "[ERROR] No PDF files found in pdfs\ directory." -ForegroundColor Red
    Write-Host ""
    Write-Host "Please add at least one PDF file:"
    Write-Host "  Copy-Item C:\path\to\document.pdf -Destination .\pdfs\"
    Write-Host ""
    exit 1
}

Write-Host "[SUCCESS] Found $pdfCount PDF file(s)" -ForegroundColor Green
Write-Host ""

# Create data directories if needed
if (-not (Test-Path "data\chroma_db")) {
    New-Item -ItemType Directory -Path "data\chroma_db" -Force | Out-Null
}

# Run the build script
Write-Host "[INFO] Starting RAG database build..." -ForegroundColor Blue
Write-Host ""

python scripts\build_rag.py

Write-Host ""
Write-Host "[SUCCESS] RAG database build complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Test retrieval: python scripts\test_retrieval.py"
Write-Host "  2. Start backend:  .\scripts\start_backend.ps1"
Write-Host ""
