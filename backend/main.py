"""
============================================
FastAPI Application Entry Point
============================================
Medical Diagnosis Chatbot Backend API
"""

import os
import sys
import json
import uuid
import time
from datetime import datetime
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.config import settings
from backend.auth import authenticate, reset_attempts, get_attempt_status
from backend.models.schemas import (
    LoginRequest, LoginResponse,
    ChatRequest, ChatResponse, Citation,
    HealthResponse,
    ResetAttemptsRequest, ResetAttemptsResponse
)
from backend.agents.orchestrator import MedicalChatOrchestrator, get_orchestrator


# ============================================
# Application Lifespan
# ============================================

# Global variables
orchestrator: Optional[MedicalChatOrchestrator] = None
start_time: float = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    global orchestrator, start_time
    
    start_time = time.time()
    print("")
    print("=" * 50)
    print("  Medical Diagnosis Chatbot - Backend Starting")
    print("=" * 50)
    print("")
    
    # Initialize orchestrator
    try:
        orchestrator = get_orchestrator()
        print("[INFO] Orchestrator initialized successfully")
        
        # Check RAG status
        if orchestrator.retriever.is_ready():
            doc_count = orchestrator.retriever.get_document_count()
            print(f"[INFO] RAG database ready with {doc_count} documents")
        else:
            print("[WARNING] RAG database not available")
            print("[WARNING] Run 'python scripts/build_rag.py' to build it")
            
    except Exception as e:
        print(f"[ERROR] Failed to initialize orchestrator: {e}")
        orchestrator = None
    
    print("")
    print(f"[INFO] Server starting on port {settings.backend_port}")
    print(f"[INFO] API docs: http://localhost:{settings.backend_port}/docs")
    print("")
    
    yield  # Server runs here
    
    # Cleanup on shutdown
    print("\n[INFO] Server shutting down...")


# ============================================
# FastAPI Application
# ============================================

app = FastAPI(
    title="Medical Diagnosis Chatbot API",
    description="RAG-powered medical assistant API for healthcare professionals",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware - allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        f"http://localhost:{settings.frontend_port}",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# Health Check Endpoints
# ============================================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - basic info"""
    return {
        "name": "Medical Diagnosis Chatbot API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    rag_status = "not_initialized"
    
    if orchestrator and orchestrator.retriever.is_ready():
        rag_status = "ready"
    elif orchestrator:
        rag_status = "initializing"
    
    return HealthResponse(
        status="ok",
        rag_status=rag_status,
        timestamp=datetime.now(),
        version="1.0.0"
    )


# ============================================
# Authentication Endpoints
# ============================================

@app.post("/auth/login", response_model=LoginResponse, tags=["Authentication"])
async def login(request: LoginRequest, req: Request):
    """
    Login endpoint with attempt limiting.
    
    - 3 failed attempts locks the account
    - Contact admin to reset
    """
    # Get client IP
    client_ip = req.client.host if req.client else "unknown"
    
    # Authenticate
    result = authenticate(
        username=request.username,
        password=request.password,
        client_ip=client_ip
    )
    
    # Generate session ID if successful
    session_id = None
    if result["success"]:
        session_id = str(uuid.uuid4())
    
    return LoginResponse(
        success=result["success"],
        message=result["message"],
        attempts_remaining=result["attempts_remaining"],
        session_id=session_id
    )


@app.get("/auth/status", tags=["Authentication"])
async def auth_status(req: Request):
    """Check login attempt status for current client"""
    client_ip = req.client.host if req.client else "unknown"
    return get_attempt_status(client_ip)


# ============================================
# Chat Endpoints
# ============================================

@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    
    Process a message through the RAG pipeline:
    1. Guardrail validation
    2. Document retrieval
    3. Response generation with citations
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Chat service not initialized. Please try again later."
        )
    
    if not orchestrator.retriever.is_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG database not initialized. Run 'python scripts/build_rag.py' first."
        )
    
    # Load chat history for session
    chat_history = load_chat_history(request.session_id)
    
    # Process through orchestrator
    result = orchestrator.chat(
        query=request.message,
        session_id=request.session_id,
        chat_history=chat_history
    )
    
    # Save messages to history
    save_chat_message(request.session_id, "user", request.message)
    save_chat_message(request.session_id, "assistant", result["response"])
    
    # Format citations
    citations = [
        Citation(
            source_file=c["source_file"],
            page=c.get("page"),
            content_snippet=c["content_snippet"],
            relevance_score=c["relevance_score"]
        )
        for c in result.get("citations", [])
    ]
    
    return ChatResponse(
        response=result["response"],
        citations=citations,
        guardrail_status=result["guardrail_status"],
        guardrail_message=result.get("guardrail_message")
    )


# ============================================
# Admin Endpoints
# ============================================

@app.post("/admin/reset-attempts", response_model=ResetAttemptsResponse, tags=["Admin"])
async def admin_reset_attempts(request: ResetAttemptsRequest):
    """Reset login attempts for an IP address (admin only)"""
    success = reset_attempts(request.client_ip)
    
    if success:
        return ResetAttemptsResponse(
            success=True,
            message=f"Login attempts reset for {request.client_ip}"
        )
    else:
        return ResetAttemptsResponse(
            success=False,
            message=f"No attempts found for {request.client_ip}"
        )


@app.get("/admin/status", tags=["Admin"])
async def admin_status():
    """Get system status (admin only)"""
    rag_documents = 0
    if orchestrator and orchestrator.retriever.is_ready():
        rag_documents = orchestrator.retriever.get_document_count()
    
    return {
        "status": "running",
        "uptime_seconds": time.time() - start_time,
        "rag_documents": rag_documents,
        "rag_ready": orchestrator.retriever.is_ready() if orchestrator else False,
        "model": settings.openai_model
    }


# ============================================
# Chat History Helpers
# ============================================

def get_history_path(session_id: str) -> Path:
    """Get the file path for a session's chat history"""
    history_dir = Path(settings.chat_history_path)
    history_dir.mkdir(parents=True, exist_ok=True)
    return history_dir / f"{session_id}.json"


def load_chat_history(session_id: str) -> list:
    """Load chat history for a session"""
    path = get_history_path(session_id)
    
    if path.exists():
        try:
            with open(path, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    
    return []


def save_chat_message(session_id: str, role: str, content: str):
    """Append a message to the session's chat history"""
    history = load_chat_history(session_id)
    
    history.append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })
    
    path = get_history_path(session_id)
    with open(path, "w") as f:
        json.dump(history, f, indent=2)


# ============================================
# Error Handlers
# ============================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    print(f"[ERROR] Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An internal error occurred. Please try again.",
            "error": str(exc)
        }
    )


# ============================================
# Main Entry Point
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=settings.backend_port,
        reload=True
    )
