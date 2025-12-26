"""
============================================
Pydantic Schemas
============================================
Request and Response models for API validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


# ============================================
# Authentication Schemas
# ============================================

class LoginRequest(BaseModel):
    """Login request payload"""
    username: str = Field(..., min_length=1, description="Username")
    password: str = Field(..., min_length=1, description="Password")


class LoginResponse(BaseModel):
    """Login response payload"""
    success: bool
    message: str
    attempts_remaining: int
    session_id: Optional[str] = None


# ============================================
# Chat Schemas
# ============================================

class ChatMessage(BaseModel):
    """Single chat message"""
    role: str = Field(..., pattern="^(user|assistant|system)$", description="Message role")
    content: str = Field(..., min_length=1, description="Message content")
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Chat request payload"""
    message: str = Field(..., min_length=1, max_length=10000, description="User message")
    session_id: str = Field(..., min_length=1, description="Session identifier")


class Citation(BaseModel):
    """Source citation for a response"""
    source_file: str = Field(..., description="Source PDF filename")
    page: Optional[int] = Field(None, description="Page number if available")
    content_snippet: str = Field(..., description="Relevant text snippet")
    relevance_score: float = Field(..., description="Similarity score (lower = more relevant)")


class ChatResponse(BaseModel):
    """Chat response payload"""
    response: str = Field(..., description="Assistant's response")
    citations: List[Citation] = Field(default=[], description="Source citations")
    guardrail_status: str = Field(..., description="Guardrail check result: passed, blocked, clarification_needed")
    guardrail_message: Optional[str] = Field(None, description="Guardrail message if not passed")


# ============================================
# Health Check Schemas
# ============================================

class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Server status")
    rag_status: str = Field(..., description="RAG database status")
    timestamp: datetime = Field(..., description="Response timestamp")
    version: str = Field(default="1.0.0", description="API version")


# ============================================
# Admin Schemas
# ============================================

class ResetAttemptsRequest(BaseModel):
    """Request to reset login attempts"""
    client_ip: str = Field(..., description="IP address to reset")


class ResetAttemptsResponse(BaseModel):
    """Response for reset attempts"""
    success: bool
    message: str


class SystemStatusResponse(BaseModel):
    """System status response"""
    status: str
    rag_documents: int
    active_sessions: int
    uptime_seconds: float
