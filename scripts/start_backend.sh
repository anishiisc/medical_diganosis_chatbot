#!/bin/bash
# ============================================
# Start Backend Server - Robust Version
# For macOS and Linux
# ============================================
# This script handles:
# - Deactivating Conda if active
# - Activating the project's virtual environment
# - Installing missing packages if needed
# - Killing any process on the target port
# - Starting the FastAPI server
#
# Usage: ./scripts/start_backend.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"
PORT=${BACKEND_PORT:-8000}

echo ""
echo "============================================"
echo "  Starting Medical Chatbot Backend"
echo "============================================"
echo ""

# Change to project directory
cd "$PROJECT_DIR"
echo -e "${BLUE}[INFO]${NC} Project directory: $PROJECT_DIR"

# ============================================
# Step 1: Deactivate Conda if active
# ============================================
if [ -n "$CONDA_DEFAULT_ENV" ]; then
    echo -e "${YELLOW}[WARNING]${NC} Conda environment detected: $CONDA_DEFAULT_ENV"
    echo -e "${BLUE}[INFO]${NC} Deactivating Conda..."
    
    # Source conda.sh to get access to conda deactivate
    if [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
        source "$HOME/anaconda3/etc/profile.d/conda.sh"
    elif [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
        source "$HOME/miniconda3/etc/profile.d/conda.sh"
    elif [ -f "/opt/anaconda3/etc/profile.d/conda.sh" ]; then
        source "/opt/anaconda3/etc/profile.d/conda.sh"
    elif [ -f "/opt/miniconda3/etc/profile.d/conda.sh" ]; then
        source "/opt/miniconda3/etc/profile.d/conda.sh"
    fi
    
    conda deactivate 2>/dev/null || true
    echo -e "${GREEN}[SUCCESS]${NC} Conda deactivated"
fi

# ============================================
# Step 2: Check/Create Virtual Environment
# ============================================
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}[WARNING]${NC} Virtual environment not found."
    echo -e "${BLUE}[INFO]${NC} Creating virtual environment..."
    
    # Try python3.11 first, then python3
    if command -v python3.11 &> /dev/null; then
        python3.11 -m venv "$VENV_DIR"
    elif command -v python3 &> /dev/null; then
        python3 -m venv "$VENV_DIR"
    else
        echo -e "${RED}[ERROR]${NC} Python not found. Please install Python 3.10+"
        exit 1
    fi
    
    echo -e "${GREEN}[SUCCESS]${NC} Virtual environment created"
fi

# ============================================
# Step 3: Activate Virtual Environment
# ============================================
echo -e "${BLUE}[INFO]${NC} Activating virtual environment..."

# Unset PYTHONPATH to avoid conflicts
unset PYTHONPATH

# Activate venv
source "$VENV_DIR/bin/activate"

# Verify activation
PYTHON_PATH=$(which python)
if [[ "$PYTHON_PATH" != *".venv"* ]]; then
    echo -e "${RED}[ERROR]${NC} Failed to activate virtual environment"
    echo "Python path: $PYTHON_PATH"
    exit 1
fi

echo -e "${GREEN}[SUCCESS]${NC} Virtual environment activated"
echo -e "${BLUE}[INFO]${NC} Python: $PYTHON_PATH"

# ============================================
# Step 4: Check/Install Uvicorn
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking uvicorn..."

if ! python -c "import uvicorn" 2>/dev/null; then
    echo -e "${YELLOW}[WARNING]${NC} Uvicorn not found. Installing..."
    pip install --quiet --upgrade pip
    pip install --quiet "uvicorn[standard]"
    echo -e "${GREEN}[SUCCESS]${NC} Uvicorn installed"
else
    echo -e "${GREEN}[SUCCESS]${NC} Uvicorn OK"
fi

# ============================================
# Step 5: Check/Install Dependencies
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking dependencies..."

NEED_INSTALL=0

# Check each required package
python -c "import langchain_openai" 2>/dev/null || NEED_INSTALL=1
python -c "import langchain" 2>/dev/null || NEED_INSTALL=1
python -c "import langchain_community" 2>/dev/null || NEED_INSTALL=1
python -c "import langchain_chroma" 2>/dev/null || NEED_INSTALL=1
python -c "import langchain_text_splitters" 2>/dev/null || NEED_INSTALL=1
python -c "import langgraph" 2>/dev/null || NEED_INSTALL=1
python -c "import fastapi" 2>/dev/null || NEED_INSTALL=1
python -c "import pydantic" 2>/dev/null || NEED_INSTALL=1
python -c "import pydantic_settings" 2>/dev/null || NEED_INSTALL=1
python -c "import openai" 2>/dev/null || NEED_INSTALL=1
python -c "import chromadb" 2>/dev/null || NEED_INSTALL=1
python -c "import pypdf" 2>/dev/null || NEED_INSTALL=1
python -c "import dotenv" 2>/dev/null || NEED_INSTALL=1

if [ $NEED_INSTALL -eq 1 ]; then
    echo -e "${YELLOW}[WARNING]${NC} Missing packages detected. Installing all dependencies..."
    pip install --quiet langchain langchain-openai langchain-community langchain-chroma langchain-text-splitters langgraph
    pip install --quiet fastapi pydantic pydantic-settings openai chromadb pypdf python-dotenv httpx tiktoken
    echo -e "${GREEN}[SUCCESS]${NC} Dependencies installed"
else
    echo -e "${GREEN}[SUCCESS]${NC} All dependencies OK"
fi

# ============================================
# Step 6: Check .env file
# ============================================
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${RED}[ERROR]${NC} .env file not found."
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

# Check for OpenAI API key
if grep -q "OPENAI_API_KEY=sk-your" "$PROJECT_DIR/.env" 2>/dev/null; then
    echo -e "${RED}[ERROR]${NC} OPENAI_API_KEY not configured in .env"
    echo "Please edit .env and add your actual OpenAI API key."
    exit 1
fi

echo -e "${GREEN}[SUCCESS]${NC} .env file OK"

# Load port from .env if available
if [ -f "$PROJECT_DIR/.env" ]; then
    export $(grep -v '^#' "$PROJECT_DIR/.env" | xargs) 2>/dev/null || true
    PORT=${BACKEND_PORT:-8000}
fi

# ============================================
# Step 7: Kill any existing process on the port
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
# Step 8: Start the server
# ============================================
echo ""
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}  Server Ready!${NC}"
echo -e "${GREEN}============================================${NC}"
echo ""
echo "  API Endpoints:"
echo "  --------------"
echo "  Health:    GET  http://localhost:$PORT/health"
echo "  Login:     POST http://localhost:$PORT/auth/login"
echo "  Chat:      POST http://localhost:$PORT/chat"
echo "  API Docs:  GET  http://localhost:$PORT/docs"
echo ""
echo "  Press Ctrl+C to stop the server"
echo ""
echo "============================================"
echo ""

# Start uvicorn using python -m (most compatible method)
exec python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port $PORT
