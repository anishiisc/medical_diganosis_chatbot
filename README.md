# Medical Diagnosis Chatbot - Environment Setup

## Quick Start Guide

This folder contains all the setup scripts and configuration files needed to set up the Medical Diagnosis Chatbot development environment.

---

## 📋 Prerequisites

Before running the setup scripts, ensure you have:

| Requirement | Version | Check Command |
|-------------|---------|---------------|
| Python | 3.10+ | `python3 --version` |
| Node.js | 18+ | `node --version` |
| npm | 9+ | `npm --version` |
| OpenAI API Key | - | Get from [OpenAI Platform](https://platform.openai.com/api-keys) |

---

## 🚀 Setup Instructions

### Option A: Automated Setup (Recommended)

#### macOS / Linux
```bash
# 1. Make the script executable
chmod +x setup.sh

# 2. Run the setup script
./setup.sh

# 3. Edit .env and add your OpenAI API key
nano .env   # or use your preferred editor

# 4. Verify installation
chmod +x scripts/verify_installation.sh
./scripts/verify_installation.sh
```

#### Windows PowerShell
```powershell
# 1. Allow script execution (run as Administrator)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 2. Run the setup script
.\setup.ps1

# 3. Edit .env and add your OpenAI API key
notepad .env

# 4. Verify installation
.\scripts\verify_installation.ps1
```

---

### Option B: Manual Setup

#### Step 1: Create Directory Structure
```bash
mkdir -p pdfs data/chroma_db data/chat_history
mkdir -p backend/agents backend/tools backend/models scripts
```

#### Step 2: Create Python Virtual Environment

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

**Windows:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
```

#### Step 3: Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### Step 4: Configure Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Edit and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

#### Step 5: Setup Frontend
```bash
cd frontend
npm install
cp .env.local.example .env.local
cd ..
```

---

## 📁 Files Included

| File | Description |
|------|-------------|
| `setup.sh` | Automated setup script for macOS/Linux |
| `setup.ps1` | Automated setup script for Windows |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variables template |
| `.gitignore` | Git ignore rules |
| `frontend/package.json` | Node.js dependencies |
| `frontend/.env.local.example` | Frontend env template |
| `scripts/start_backend.sh` | Start backend (macOS/Linux) |
| `scripts/start_backend.ps1` | Start backend (Windows) |
| `scripts/start_frontend.sh` | Start frontend (macOS/Linux) |
| `scripts/start_frontend.ps1` | Start frontend (Windows) |
| `scripts/verify_installation.sh` | Verify setup (macOS/Linux) |
| `scripts/verify_installation.ps1` | Verify setup (Windows) |

---

## ⚙️ Configuration

### Required: OpenAI API Key

Edit `.env` and replace with your actual API key:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### Optional: Change Login Credentials

Default credentials (for demo purposes):
```
AUTH_USERNAME=admin
AUTH_PASSWORD=medical123
```

Change these in `.env` for your demo.

---

## 🏃 Running the Application

### After Setup Complete:

**Terminal 1 - Start Backend:**
```bash
# macOS/Linux
./scripts/start_backend.sh

# Windows
.\scripts\start_backend.ps1
```

**Terminal 2 - Start Frontend:**
```bash
# macOS/Linux
./scripts/start_frontend.sh

# Windows
.\scripts\start_frontend.ps1
```

**Access the Application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## ✅ Verification Checklist

After setup, verify:

- [ ] `.venv/` directory exists
- [ ] `.env` file exists with valid `OPENAI_API_KEY`
- [ ] `pdfs/` directory exists (add your PDF files here)
- [ ] `data/` directory exists
- [ ] `frontend/node_modules/` exists
- [ ] `python -c "import langchain; print('OK')"` works
- [ ] `python -c "import chromadb; print('OK')"` works

---

## 🔧 Troubleshooting

### Python not found
- macOS: `brew install python@3.11`
- Ubuntu: `sudo apt install python3.11 python3.11-venv`
- Windows: Download from [python.org](https://www.python.org/downloads/)

### Node.js not found
- macOS: `brew install node`
- Ubuntu: `curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash - && sudo apt install nodejs`
- Windows: Download from [nodejs.org](https://nodejs.org/)

### Permission denied (macOS/Linux)
```bash
chmod +x setup.sh
chmod +x scripts/*.sh
```

### PowerShell script blocked (Windows)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### pip install fails
```bash
# Try with --user flag
pip install -r requirements.txt --user

# Or upgrade pip first
python -m pip install --upgrade pip
```

---

## 📞 Next Steps

After environment setup:

1. **Add PDF files** to `pdfs/` directory
2. **Build RAG database**: `python scripts/build_rag.py`
3. **Start servers** and test the application

---

## 📄 License

For educational use - Plaksha University
