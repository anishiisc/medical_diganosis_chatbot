#!/bin/bash
# ============================================
# Test Backend API - macOS Compatible
# ============================================

BASE_URL="http://localhost:8000"

echo ""
echo "============================================"
echo "  Testing Medical Chatbot Backend API"
echo "============================================"
echo ""

# Test 1: Health Check
echo "[TEST 1] Health Check"
echo "GET $BASE_URL/health"
echo ""
curl -s "$BASE_URL/health" | python3 -m json.tool
echo ""
echo "--------------------------------------------"
echo ""

# Test 2: Login Success
echo "[TEST 2] Login (Valid Credentials)"
echo "POST $BASE_URL/auth/login"
echo ""
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "medical123"}')
echo "$LOGIN_RESPONSE" | python3 -m json.tool

# Extract session_id
SESSION_ID=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('session_id', 'test-123'))" 2>/dev/null || echo "test-123")
echo ""
echo "Session ID: $SESSION_ID"
echo ""
echo "--------------------------------------------"
echo ""

# Test 3: Login Failure
echo "[TEST 3] Login (Invalid Credentials)"
echo "POST $BASE_URL/auth/login"
echo ""
curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "wrongpassword"}' | python3 -m json.tool
echo ""
echo "--------------------------------------------"
echo ""

# Test 4: Chat Query
echo "[TEST 4] Chat Query (Medical Question)"
echo "POST $BASE_URL/chat"
echo "Question: What is the recommended dosage for amoxicillin?"
echo ""
curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"What is the recommended dosage for amoxicillin?\", \"session_id\": \"$SESSION_ID\"}" | python3 -m json.tool
echo ""
echo "--------------------------------------------"
echo ""

# Test 5: Guardrail Test
echo "[TEST 5] Guardrail Test (Off-Topic Query)"
echo "POST $BASE_URL/chat"
echo "Question: What is the weather today?"
echo ""
curl -s -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"What is the weather today?\", \"session_id\": \"$SESSION_ID\"}" | python3 -m json.tool
echo ""
echo "--------------------------------------------"
echo ""

# Test 6: Admin Status
echo "[TEST 6] Admin Status"
echo "GET $BASE_URL/admin/status"
echo ""
curl -s "$BASE_URL/admin/status" | python3 -m json.tool
echo ""

echo "============================================"
echo "  All Tests Complete!"
echo "============================================"
echo ""
echo "Interactive API Docs: $BASE_URL/docs"
echo ""
