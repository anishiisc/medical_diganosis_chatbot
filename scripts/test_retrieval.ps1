# ============================================
# Test RAG Retrieval Script
# For Windows PowerShell
# ============================================
# Usage: 
#   .\scripts\test_retrieval.ps1
#   .\scripts\test_retrieval.ps1 "your custom query"

$ErrorActionPreference = "Stop"

# Check if virtual environment exists
if (-not (Test-Path ".venv")) {
    Write-Host "[ERROR] Virtual environment not found." -ForegroundColor Red
    Write-Host "Please run setup.ps1 first."
    exit 1
}

# Activate virtual environment
& .\.venv\Scripts\Activate.ps1

# Check if ChromaDB exists
if (-not (Test-Path "data\chroma_db")) {
    Write-Host "[ERROR] ChromaDB not found." -ForegroundColor Red
    Write-Host "Please run: .\scripts\build_rag.ps1 first"
    exit 1
}

# Run test script with optional query argument
if ($args.Count -gt 0) {
    $query = $args -join " "
    python scripts\test_retrieval.py $query
} else {
    python scripts\test_retrieval.py
}
