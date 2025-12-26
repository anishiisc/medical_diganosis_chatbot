#!/bin/bash
# ============================================
# Build RAG Database Script
# For macOS and Linux
# ============================================
# Usage: ./scripts/build_rag.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo "============================================"
echo "  Build RAG Database"
echo "============================================"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "${RED}[ERROR]${NC} Virtual environment not found."
    echo "Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
echo -e "${BLUE}[INFO]${NC} Activating virtual environment..."
source .venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${RED}[ERROR]${NC} .env file not found."
    echo "Please copy .env.example to .env and add your OPENAI_API_KEY"
    exit 1
fi

# Check for OpenAI API key
if grep -q "OPENAI_API_KEY=sk-your" .env 2>/dev/null; then
    echo -e "${RED}[ERROR]${NC} OPENAI_API_KEY not configured in .env"
    echo "Please edit .env and add your actual OpenAI API key."
    exit 1
fi

# Check pdfs directory
if [ ! -d "pdfs" ]; then
    echo -e "${YELLOW}[WARNING]${NC} Creating pdfs/ directory..."
    mkdir -p pdfs
fi

# Check for PDF files
PDF_COUNT=$(ls -1 pdfs/*.pdf 2>/dev/null | wc -l)
if [ "$PDF_COUNT" -eq 0 ]; then
    echo -e "${RED}[ERROR]${NC} No PDF files found in pdfs/ directory."
    echo ""
    echo "Please add at least one PDF file:"
    echo "  cp /path/to/your/document.pdf ./pdfs/"
    echo ""
    exit 1
fi

echo -e "${GREEN}[SUCCESS]${NC} Found $PDF_COUNT PDF file(s)"
echo ""

# Create data directories if needed
mkdir -p data/chroma_db

# Run the build script
echo -e "${BLUE}[INFO]${NC} Starting RAG database build..."
echo ""

python scripts/build_rag.py

echo ""
echo -e "${GREEN}[SUCCESS]${NC} RAG database build complete!"
echo ""
echo "Next steps:"
echo "  1. Test retrieval: python scripts/test_retrieval.py"
echo "  2. Start backend:  ./scripts/start_backend.sh"
echo ""
