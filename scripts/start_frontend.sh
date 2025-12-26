#!/bin/bash
# ============================================
# Start Frontend Server - Robust Version
# For macOS and Linux
# ============================================
# Usage: ./scripts/start_frontend.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FRONTEND_DIR="$PROJECT_DIR/frontend"
PORT=${FRONTEND_PORT:-3000}

echo ""
echo "============================================"
echo "  Starting Medical Chatbot Frontend"
echo "============================================"
echo ""

# Change to project directory
cd "$PROJECT_DIR"
echo -e "${BLUE}[INFO]${NC} Project directory: $PROJECT_DIR"

# ============================================
# Step 1: Check Node.js
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking Node.js..."

if ! command -v node &> /dev/null; then
    echo -e "${RED}[ERROR]${NC} Node.js not found."
    echo "Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi

NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo -e "${RED}[ERROR]${NC} Node.js 18+ required. Found: $(node -v)"
    exit 1
fi

echo -e "${GREEN}[SUCCESS]${NC} Node.js $(node -v) OK"

# ============================================
# Step 2: Check npm
# ============================================
if ! command -v npm &> /dev/null; then
    echo -e "${RED}[ERROR]${NC} npm not found."
    exit 1
fi

echo -e "${GREEN}[SUCCESS]${NC} npm $(npm -v) OK"

# ============================================
# Step 3: Check frontend directory
# ============================================
if [ ! -d "$FRONTEND_DIR" ]; then
    echo -e "${RED}[ERROR]${NC} Frontend directory not found: $FRONTEND_DIR"
    exit 1
fi

cd "$FRONTEND_DIR"
echo -e "${BLUE}[INFO]${NC} Frontend directory: $FRONTEND_DIR"

# ============================================
# Step 4: Check/Install dependencies
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking dependencies..."

if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}[WARNING]${NC} node_modules not found. Installing dependencies..."
    npm install
    echo -e "${GREEN}[SUCCESS]${NC} Dependencies installed"
else
    echo -e "${GREEN}[SUCCESS]${NC} Dependencies OK"
fi

# ============================================
# Step 5: Create .env.local if missing
# ============================================
if [ ! -f ".env.local" ]; then
    if [ -f ".env.local.example" ]; then
        echo -e "${YELLOW}[WARNING]${NC} Creating .env.local from example..."
        cp .env.local.example .env.local
        echo -e "${GREEN}[SUCCESS]${NC} .env.local created"
    fi
fi

# ============================================
# Step 6: Kill any existing process on the port
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking port $PORT..."

if lsof -i :$PORT > /dev/null 2>&1; then
    echo -e "${YELLOW}[WARNING]${NC} Port $PORT is in use. Killing existing process..."
    kill -9 $(lsof -t -i:$PORT) 2>/dev/null || true
    sleep 1
    echo -e "${GREEN}[SUCCESS]${NC} Port $PORT freed"
else
    echo -e "${GREEN}[SUCCESS]${NC} Port $PORT available"
fi

# ============================================
# Step 7: Check if backend is running
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking backend status..."

if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}[SUCCESS]${NC} Backend is running on port 8000"
else
    echo -e "${YELLOW}[WARNING]${NC} Backend not detected on port 8000"
    echo -e "${YELLOW}[WARNING]${NC} Make sure to start the backend first: ./scripts/start_backend.sh"
fi

# ============================================
# Step 8: Start the server
# ============================================
echo ""
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}  Frontend Ready!${NC}"
echo -e "${GREEN}============================================${NC}"
echo ""
echo "  Application URL: http://localhost:$PORT"
echo ""
echo "  Login Credentials:"
echo "    Username: admin"
echo "    Password: medical123"
echo ""
echo "  Press Ctrl+C to stop the server"
echo ""
echo "============================================"
echo ""

# Start Next.js
exec npm run dev
