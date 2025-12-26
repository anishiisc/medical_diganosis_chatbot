#!/bin/bash
# ============================================
# Verify Installation Script
# For macOS and Linux
# ============================================

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo "============================================"
echo "  Installation Verification"
echo "============================================"
echo ""

ERRORS=0

# Check Python
echo -n "Python 3.10+: "
if command -v python3 &> /dev/null; then
    VERSION=$(python3 --version 2>&1)
    echo -e "${GREEN}✓${NC} $VERSION"
else
    echo -e "${RED}✗ Not found${NC}"
    ((ERRORS++))
fi

# Check Node.js
echo -n "Node.js 18+: "
if command -v node &> /dev/null; then
    VERSION=$(node --version)
    echo -e "${GREEN}✓${NC} $VERSION"
else
    echo -e "${RED}✗ Not found${NC}"
    ((ERRORS++))
fi

# Check npm
echo -n "npm: "
if command -v npm &> /dev/null; then
    VERSION=$(npm --version)
    echo -e "${GREEN}✓${NC} v$VERSION"
else
    echo -e "${RED}✗ Not found${NC}"
    ((ERRORS++))
fi

# Check virtual environment
echo -n "Virtual environment: "
if [ -d ".venv" ]; then
    echo -e "${GREEN}✓${NC} .venv/ exists"
else
    echo -e "${RED}✗ Not found${NC}"
    ((ERRORS++))
fi

# Check .env file
echo -n ".env file: "
if [ -f ".env" ]; then
    echo -e "${GREEN}✓${NC} exists"
    
    # Check for API key
    echo -n "  └─ OPENAI_API_KEY: "
    if grep -q "OPENAI_API_KEY=sk-" .env 2>/dev/null; then
        echo -e "${GREEN}✓${NC} configured"
    else
        echo -e "${YELLOW}⚠ Not configured (edit .env)${NC}"
    fi
else
    echo -e "${RED}✗ Not found${NC}"
    ((ERRORS++))
fi

# Check directories
echo -n "pdfs/ directory: "
if [ -d "pdfs" ]; then
    PDF_COUNT=$(ls -1 pdfs/*.pdf 2>/dev/null | wc -l)
    echo -e "${GREEN}✓${NC} exists ($PDF_COUNT PDF files)"
else
    echo -e "${RED}✗ Not found${NC}"
    ((ERRORS++))
fi

echo -n "data/ directory: "
if [ -d "data" ]; then
    echo -e "${GREEN}✓${NC} exists"
else
    echo -e "${RED}✗ Not found${NC}"
    ((ERRORS++))
fi

# Check frontend
echo -n "frontend/ setup: "
if [ -d "frontend/node_modules" ]; then
    echo -e "${GREEN}✓${NC} node_modules installed"
else
    echo -e "${YELLOW}⚠ Run 'cd frontend && npm install'${NC}"
fi

# Check Python packages (if venv activated)
echo ""
echo "Python packages (activate venv first):"
if [ -d ".venv" ]; then
    source .venv/bin/activate 2>/dev/null
    
    for pkg in fastapi langchain langgraph chromadb openai; do
        echo -n "  └─ $pkg: "
        if pip show $pkg &> /dev/null; then
            VERSION=$(pip show $pkg | grep Version | cut -d' ' -f2)
            echo -e "${GREEN}✓${NC} v$VERSION"
        else
            echo -e "${RED}✗ Not installed${NC}"
            ((ERRORS++))
        fi
    done
fi

# Summary
echo ""
echo "============================================"
if [ $ERRORS -eq 0 ]; then
    echo -e "  ${GREEN}All checks passed!${NC}"
else
    echo -e "  ${RED}$ERRORS issue(s) found${NC}"
fi
echo "============================================"
echo ""
