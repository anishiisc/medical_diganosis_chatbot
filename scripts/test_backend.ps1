# ============================================
# Test Backend API Endpoints
# For Windows PowerShell
# ============================================
# Usage: .\scripts\test_backend.ps1

$BASE_URL = "http://localhost:8000"

Write-Host ""
Write-Host "============================================"
Write-Host "  Testing Medical Chatbot Backend API"
Write-Host "============================================"
Write-Host ""

# Test 1: Health Check
Write-Host "[TEST 1] Health Check" -ForegroundColor Blue
Write-Host "GET $BASE_URL/health" -ForegroundColor Cyan
Write-Host ""

try {
    $health = Invoke-RestMethod -Uri "$BASE_URL/health" -Method Get
    Write-Host "Status: OK" -ForegroundColor Green
    $health | ConvertTo-Json
} catch {
    Write-Host "Server not responding. Make sure backend is running." -ForegroundColor Red
    Write-Host "Run: .\scripts\start_backend.ps1"
    exit 1
}

Write-Host ""
Write-Host "--------------------------------------------"
Write-Host ""

# Test 2: Login Success
Write-Host "[TEST 2] Login (Valid Credentials)" -ForegroundColor Blue
Write-Host "POST $BASE_URL/auth/login" -ForegroundColor Cyan
Write-Host ""

$loginBody = @{
    username = "admin"
    password = "medical123"
} | ConvertTo-Json

try {
    $login = Invoke-RestMethod -Uri "$BASE_URL/auth/login" -Method Post -Body $loginBody -ContentType "application/json"
    Write-Host "Status: OK" -ForegroundColor Green
    $login | ConvertTo-Json
    $sessionId = $login.session_id
} catch {
    Write-Host "Login failed" -ForegroundColor Red
    $_.Exception.Message
}

Write-Host ""
Write-Host "--------------------------------------------"
Write-Host ""

# Test 3: Login Failure
Write-Host "[TEST 3] Login (Invalid Credentials)" -ForegroundColor Blue
Write-Host "POST $BASE_URL/auth/login" -ForegroundColor Cyan
Write-Host ""

$loginFailBody = @{
    username = "admin"
    password = "wrongpassword"
} | ConvertTo-Json

try {
    $loginFail = Invoke-RestMethod -Uri "$BASE_URL/auth/login" -Method Post -Body $loginFailBody -ContentType "application/json"
    Write-Host "Expected: Login failure" -ForegroundColor Yellow
    $loginFail | ConvertTo-Json
} catch {
    Write-Host "Expected failure occurred" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "--------------------------------------------"
Write-Host ""

# Test 4: Chat Query
Write-Host "[TEST 4] Chat Query" -ForegroundColor Blue
Write-Host "POST $BASE_URL/chat" -ForegroundColor Cyan
Write-Host ""

if (-not $sessionId) {
    $sessionId = "test-session-" + (Get-Date -Format "yyyyMMddHHmmss")
}

$chatBody = @{
    message = "What is the recommended dosage for amoxicillin?"
    session_id = $sessionId
} | ConvertTo-Json

try {
    $chat = Invoke-RestMethod -Uri "$BASE_URL/chat" -Method Post -Body $chatBody -ContentType "application/json"
    Write-Host "Status: OK" -ForegroundColor Green
    Write-Host ""
    Write-Host "Response:"
    $chat | ConvertTo-Json -Depth 5
} catch {
    if ($_.Exception.Response.StatusCode -eq 503) {
        Write-Host "RAG database not available" -ForegroundColor Yellow
        Write-Host "Run: python scripts\build_rag.py"
    } else {
        Write-Host "Chat failed" -ForegroundColor Red
        $_.Exception.Message
    }
}

Write-Host ""
Write-Host "--------------------------------------------"
Write-Host ""

# Test 5: Guardrail Test
Write-Host "[TEST 5] Guardrail Test (Off-Topic Query)" -ForegroundColor Blue
Write-Host "POST $BASE_URL/chat" -ForegroundColor Cyan
Write-Host ""

$guardrailBody = @{
    message = "What is the weather today?"
    session_id = $sessionId
} | ConvertTo-Json

try {
    $guardrail = Invoke-RestMethod -Uri "$BASE_URL/chat" -Method Post -Body $guardrailBody -ContentType "application/json"
    Write-Host "Status: OK" -ForegroundColor Green
    Write-Host "Guardrail Status: $($guardrail.guardrail_status)"
    $guardrail | ConvertTo-Json -Depth 3
} catch {
    Write-Host "Request failed" -ForegroundColor Red
}

Write-Host ""
Write-Host "--------------------------------------------"
Write-Host ""

# Test 6: Admin Status
Write-Host "[TEST 6] Admin Status" -ForegroundColor Blue
Write-Host "GET $BASE_URL/admin/status" -ForegroundColor Cyan
Write-Host ""

try {
    $admin = Invoke-RestMethod -Uri "$BASE_URL/admin/status" -Method Get
    $admin | ConvertTo-Json
} catch {
    Write-Host "Admin status failed" -ForegroundColor Red
}

Write-Host ""
Write-Host "============================================"
Write-Host "  Backend API Testing Complete!" -ForegroundColor Green
Write-Host "============================================"
Write-Host ""
Write-Host "Interactive API Documentation: $BASE_URL/docs"
Write-Host ""
