#!/bin/bash
# ============================================
# Medical Diagnosis Chatbot - Complete Setup Script
# For macOS and Linux
# ============================================
# Usage: chmod +x setup.sh && ./setup.sh

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ============================================
# CONFIGURATION - Change this if needed
# ============================================
# Try python3.11 first, then python3.10, then python3
if command -v python3.11 &> /dev/null; then
    PYTHON_CMD="python3.11"
elif command -v python3.10 &> /dev/null; then
    PYTHON_CMD="python3.10"
else
    PYTHON_CMD="python3"
fi

# Print colored message
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Header
echo ""
echo "============================================"
echo "  Medical Diagnosis Chatbot - Setup Script"
echo "============================================"
echo ""

# Check Python version
print_status "Checking Python version..."
print_status "Using Python command: $PYTHON_CMD"

if command -v $PYTHON_CMD &> /dev/null; then
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2)
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)
    
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
        print_success "Python $PYTHON_VERSION found"
    else
        print_error "Python 3.10+ required. Found: $PYTHON_VERSION"
        print_error "Try installing: brew install python@3.11"
        exit 1
    fi
else
    print_error "$PYTHON_CMD not found. Please install Python 3.10+"
    exit 1
fi

# Check Node.js version
print_status "Checking Node.js version..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version | cut -d'v' -f2)
    NODE_MAJOR=$(echo $NODE_VERSION | cut -d'.' -f1)
    
    if [ "$NODE_MAJOR" -ge 18 ]; then
        print_success "Node.js v$NODE_VERSION found"
    else
        print_warning "Node.js 18+ recommended. Found: v$NODE_VERSION"
    fi
else
    print_error "Node.js not found. Please install Node.js 18+"
    exit 1
fi

# Check npm
print_status "Checking npm..."
if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    print_success "npm v$NPM_VERSION found"
else
    print_error "npm not found. Please install npm"
    exit 1
fi

echo ""
print_status "Creating project directory structure..."

# Create directories
mkdir -p pdfs
mkdir -p data/chroma_db
mkdir -p data/chat_history
mkdir -p backend/agents
mkdir -p backend/tools
mkdir -p backend/models
mkdir -p scripts

# Create .gitkeep files to preserve empty directories
touch pdfs/.gitkeep
touch data/.gitkeep

print_success "Directory structure created"

# Create Python virtual environment
echo ""
print_status "Creating Python virtual environment using $PYTHON_CMD..."

if [ -d ".venv" ]; then
    print_warning "Virtual environment already exists. Skipping creation."
else
    $PYTHON_CMD -m venv .venv
    print_success "Virtual environment created at .venv/"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source .venv/bin/activate
print_success "Virtual environment activated"

# Verify Python version in venv
VENV_PYTHON_VERSION=$(python --version 2>&1)
print_success "Virtual environment Python: $VENV_PYTHON_VERSION"

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip --quiet
print_success "pip upgraded"

# Install Python dependencies
echo ""
print_status "Installing Python dependencies..."
print_status "This may take a few minutes..."

if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt --quiet
    print_success "Python dependencies installed"
else
    print_error "requirements.txt not found!"
    exit 1
fi

# Setup environment file
echo ""
print_status "Setting up environment configuration..."

if [ -f ".env" ]; then
    print_warning ".env file already exists. Skipping."
else
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_success ".env file created from template"
        print_warning "IMPORTANT: Edit .env and add your OPENAI_API_KEY!"
    else
        print_error ".env.example not found!"
    fi
fi

# Setup frontend
echo ""
print_status "Setting up frontend..."

if [ -d "frontend" ]; then
    cd frontend
    
    # Install npm dependencies
    print_status "Installing npm dependencies..."
    npm install --silent
    print_success "npm dependencies installed"
    
    # Setup frontend env
    if [ -f ".env.local" ]; then
        print_warning ".env.local already exists. Skipping."
    else
        if [ -f ".env.local.example" ]; then
            cp .env.local.example .env.local
            print_success "frontend/.env.local created"
        fi
    fi
    
    cd ..
else
    print_warning "frontend/ directory not found. Skipping frontend setup."
fi

# Final summary
echo ""
echo "============================================"
echo "  Setup Complete!"
echo "============================================"
echo ""
print_success "Environment setup finished successfully!"
echo ""
echo "Next steps:"
echo "  1. Edit .env and add your OPENAI_API_KEY"
echo "  2. Place your PDF files in the pdfs/ directory"
echo "  3. Run: source .venv/bin/activate"
echo "  4. Run: python scripts/build_rag.py"
echo "  5. Run: ./scripts/start_backend.sh"
echo "  6. Run: ./scripts/start_frontend.sh (in new terminal)"
echo ""
echo "Default login credentials (change in .env):"
echo "  Username: admin"
echo "  Password: medical123"
echo ""
