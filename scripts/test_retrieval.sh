#!/bin/bash
# ============================================
# Test RAG Retrieval Script
# For macOS and Linux
# ============================================
# Usage: 
#   ./scripts/test_retrieval.sh
#   ./scripts/test_retrieval.sh "your custom query"

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "${RED}[ERROR]${NC} Virtual environment not found."
    echo "Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Check if ChromaDB exists
if [ ! -d "data/chroma_db" ]; then
    echo -e "${RED}[ERROR]${NC} ChromaDB not found."
    echo "Please run: ./scripts/build_rag.sh first"
    exit 1
fi

# Run test script with optional query argument
if [ -n "$1" ]; then
    python scripts/test_retrieval.py "$@"
else
    python scripts/test_retrieval.py
fi
