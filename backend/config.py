"""
============================================
Application Configuration
============================================
Loads environment variables and provides settings for the application.
"""

import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from typing import Optional

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    
    # Authentication (Hardcoded for Demo)
    auth_username: str = os.getenv("AUTH_USERNAME", "admin")
    auth_password: str = os.getenv("AUTH_PASSWORD", "medical123")
    max_login_attempts: int = int(os.getenv("MAX_LOGIN_ATTEMPTS", "3"))
    
    # Paths
    pdf_directory: str = os.getenv("PDF_DIRECTORY", "./pdfs")
    chroma_db_path: str = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
    chat_history_path: str = os.getenv("CHAT_HISTORY_PATH", "./data/chat_history")
    
    # Server Configuration
    backend_port: int = int(os.getenv("BACKEND_PORT", "8000"))
    frontend_port: int = int(os.getenv("FRONTEND_PORT", "3000"))
    
    # RAG Configuration
    retrieval_top_k: int = int(os.getenv("RETRIEVAL_TOP_K", "5"))
    
    class Config:
        env_file = ".env"
        extra = "allow"


# Global settings instance
settings = Settings()


def validate_settings() -> bool:
    """Validate that required settings are configured"""
    errors = []
    
    if not settings.openai_api_key or settings.openai_api_key == "sk-your-openai-api-key-here":
        errors.append("OPENAI_API_KEY not configured")
    
    if not os.path.exists(settings.chroma_db_path):
        errors.append(f"ChromaDB not found at {settings.chroma_db_path}")
    
    if errors:
        print("Configuration errors:")
        for error in errors:
            print(f"  - {error}")
        return False
    
    return True
