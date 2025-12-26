# ============================================
# Verify Installation Script
# For Windows PowerShell
# ============================================

Write-Host ""
Write-Host "============================================"
Write-Host "  Installation Verification"
Write-Host "============================================"
Write-Host ""

$ERRORS = 0

# Check Python
Write-Host -NoNewline "Python 3.10+: "
try {
    $version = python --version 2>&1
    Write-Host "$version" -ForegroundColor Green
} catch {
    Write-Host "Not found" -ForegroundColor Red
    $ERRORS++
}

# Check Node.js
Write-Host -NoNewline "Node.js 18+: "
try {
    $version = node --version
    Write-Host "$version" -ForegroundColor Green
} catch {
    Write-Host "Not found" -ForegroundColor Red
    $ERRORS++
}

# Check npm
Write-Host -NoNewline "npm: "
try {
    $version = npm --version
    Write-Host "v$version" -ForegroundColor Green
} catch {
    Write-Host "Not found" -ForegroundColor Red
    $ERRORS++
}

# Check virtual environment
Write-Host -NoNewline "Virtual environment: "
if (Test-Path ".venv") {
    Write-Host ".venv\ exists" -ForegroundColor Green
} else {
    Write-Host "Not found" -ForegroundColor Red
    $ERRORS++
}

# Check .env file
Write-Host -NoNewline ".env file: "
if (Test-Path ".env") {
    Write-Host "exists" -ForegroundColor Green
    
    # Check for API key
    Write-Host -NoNewline "  +-- OPENAI_API_KEY: "
    $content = Get-Content ".env" -Raw
    if ($content -match "OPENAI_API_KEY=sk-") {
        Write-Host "configured" -ForegroundColor Green
    } else {
        Write-Host "Not configured (edit .env)" -ForegroundColor Yellow
    }
} else {
    Write-Host "Not found" -ForegroundColor Red
    $ERRORS++
}

# Check directories
Write-Host -NoNewline "pdfs\ directory: "
if (Test-Path "pdfs") {
    $pdfCount = (Get-ChildItem -Path "pdfs" -Filter "*.pdf" -ErrorAction SilentlyContinue | Measure-Object).Count
    Write-Host "exists ($pdfCount PDF files)" -ForegroundColor Green
} else {
    Write-Host "Not found" -ForegroundColor Red
    $ERRORS++
}

Write-Host -NoNewline "data\ directory: "
if (Test-Path "data") {
    Write-Host "exists" -ForegroundColor Green
} else {
    Write-Host "Not found" -ForegroundColor Red
    $ERRORS++
}

# Check frontend
Write-Host -NoNewline "frontend\ setup: "
if (Test-Path "frontend\node_modules") {
    Write-Host "node_modules installed" -ForegroundColor Green
} else {
    Write-Host "Run 'cd frontend; npm install'" -ForegroundColor Yellow
}

# Check Python packages
Write-Host ""
Write-Host "Python packages (activate venv first):"

if (Test-Path ".venv") {
    & .\.venv\Scripts\Activate.ps1 2>$null
    
    $packages = @("fastapi", "langchain", "langgraph", "chromadb", "openai")
    foreach ($pkg in $packages) {
        Write-Host -NoNewline "  +-- ${pkg}: "
        try {
            $result = pip show $pkg 2>$null
            if ($result) {
                $version = ($result | Select-String "Version:").ToString().Split(":")[1].Trim()
                Write-Host "v$version" -ForegroundColor Green
            } else {
                Write-Host "Not installed" -ForegroundColor Red
                $ERRORS++
            }
        } catch {
            Write-Host "Not installed" -ForegroundColor Red
            $ERRORS++
        }
    }
}

# Summary
Write-Host ""
Write-Host "============================================"
if ($ERRORS -eq 0) {
    Write-Host "  All checks passed!" -ForegroundColor Green
} else {
    Write-Host "  $ERRORS issue(s) found" -ForegroundColor Red
}
Write-Host "============================================"
Write-Host ""
