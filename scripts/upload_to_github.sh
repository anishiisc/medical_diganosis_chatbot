#!/bin/bash
# ============================================
# Upload Codebase to GitHub
# ============================================
# Repository: https://github.com/anishiisc/medical_diganosis_chatbot.git
#
# Usage: ./scripts/upload_to_github.sh
# ============================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
REPO_URL="https://github.com/anishiisc/medical_diganosis_chatbot.git"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo ""
echo "============================================"
echo "  Upload to GitHub"
echo "============================================"
echo ""
echo "Repository: $REPO_URL"
echo "Directory:  $PROJECT_DIR"
echo ""

cd "$PROJECT_DIR"

# ============================================
# Step 1: Check if git is installed
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking git installation..."

if ! command -v git &> /dev/null; then
    echo -e "${RED}[ERROR]${NC} Git is not installed."
    echo "Please install git: https://git-scm.com/downloads"
    exit 1
fi

echo -e "${GREEN}[SUCCESS]${NC} Git $(git --version | cut -d' ' -f3) found"

# ============================================
# Step 2: Create .gitignore if not exists
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking .gitignore..."

if [ ! -f ".gitignore" ]; then
    echo -e "${YELLOW}[WARNING]${NC} Creating .gitignore..."
    cat > .gitignore << 'EOF'
# ============================================
# Medical Diagnosis Chatbot - .gitignore
# ============================================

# Environment
.env
.env.local
.env.*.local

# Python
.venv/
venv/
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
pip-log.txt
pip-delete-this-directory.txt
.mypy_cache/
.pytest_cache/

# Node.js
node_modules/
.next/
out/
.npm
*.log
npm-debug.log*

# Data directories (contain user data)
data/chroma_db/
data/chat_history/

# Keep the pdfs folder structure but ignore PDF files
pdfs/*.pdf

# IDE
.idea/
.vscode/
*.swp
*.swo
*~
.DS_Store

# Build outputs
dist/
build/
*.egg-info/

# Logs
logs/
*.log

# Temporary files
tmp/
temp/
*.tmp
EOF
    echo -e "${GREEN}[SUCCESS]${NC} .gitignore created"
else
    echo -e "${GREEN}[SUCCESS]${NC} .gitignore exists"
fi

# ============================================
# Step 3: Create placeholder files for empty dirs
# ============================================
echo -e "${BLUE}[INFO]${NC} Creating placeholder files..."

# Create .gitkeep files to preserve directory structure
mkdir -p pdfs data/chroma_db data/chat_history

[ ! -f "pdfs/.gitkeep" ] && touch pdfs/.gitkeep
[ ! -f "data/.gitkeep" ] && touch data/.gitkeep
[ ! -f "data/chroma_db/.gitkeep" ] && touch data/chroma_db/.gitkeep
[ ! -f "data/chat_history/.gitkeep" ] && touch data/chat_history/.gitkeep

echo -e "${GREEN}[SUCCESS]${NC} Placeholder files created"

# ============================================
# Step 4: Initialize git if needed
# ============================================
echo -e "${BLUE}[INFO]${NC} Checking git repository..."

if [ ! -d ".git" ]; then
    echo -e "${YELLOW}[WARNING]${NC} Initializing git repository..."
    git init
    echo -e "${GREEN}[SUCCESS]${NC} Git repository initialized"
else
    echo -e "${GREEN}[SUCCESS]${NC} Git repository exists"
fi

# ============================================
# Step 5: Configure remote
# ============================================
echo -e "${BLUE}[INFO]${NC} Configuring remote..."

# Check if origin exists
if git remote | grep -q "origin"; then
    # Update existing remote
    git remote set-url origin "$REPO_URL"
    echo -e "${GREEN}[SUCCESS]${NC} Remote 'origin' updated"
else
    # Add new remote
    git remote add origin "$REPO_URL"
    echo -e "${GREEN}[SUCCESS]${NC} Remote 'origin' added"
fi

# ============================================
# Step 6: Stage all files
# ============================================
echo -e "${BLUE}[INFO]${NC} Staging files..."

git add -A

# Show what will be committed
echo ""
echo -e "${BLUE}[INFO]${NC} Files to be committed:"
git status --short | head -30
FILE_COUNT=$(git status --short | wc -l)
if [ "$FILE_COUNT" -gt 30 ]; then
    echo "... and $((FILE_COUNT - 30)) more files"
fi
echo ""

# ============================================
# Step 7: Commit
# ============================================
echo -e "${BLUE}[INFO]${NC} Creating commit..."

# Check if there are changes to commit
if git diff --cached --quiet; then
    echo -e "${YELLOW}[WARNING]${NC} No changes to commit"
else
    # Get commit message
    COMMIT_MSG="Initial commit: Medical Diagnosis Chatbot"
    
    # Check if this is not the first commit
    if git log -1 &> /dev/null; then
        COMMIT_MSG="Update: Medical Diagnosis Chatbot - $(date '+%Y-%m-%d %H:%M')"
    fi
    
    git commit -m "$COMMIT_MSG"
    echo -e "${GREEN}[SUCCESS]${NC} Committed: $COMMIT_MSG"
fi

# ============================================
# Step 8: Set default branch to main
# ============================================
echo -e "${BLUE}[INFO]${NC} Setting default branch..."

# Rename master to main if needed
CURRENT_BRANCH=$(git branch --show-current)
if [ "$CURRENT_BRANCH" = "master" ]; then
    git branch -M main
    echo -e "${GREEN}[SUCCESS]${NC} Branch renamed to 'main'"
fi

# ============================================
# Step 9: Push to GitHub
# ============================================
echo ""
echo -e "${BLUE}[INFO]${NC} Pushing to GitHub..."
echo -e "${YELLOW}[NOTE]${NC} You may be prompted for GitHub credentials"
echo ""

# Push with upstream tracking
git push -u origin main

echo ""
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}  Upload Complete!${NC}"
echo -e "${GREEN}============================================${NC}"
echo ""
echo "  Repository: $REPO_URL"
echo ""
echo "  View your code at:"
echo "  https://github.com/anishiisc/medical_diganosis_chatbot"
echo ""
echo "============================================"
