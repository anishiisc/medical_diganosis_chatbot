"""
============================================
Authentication Module
============================================
Simple authentication with login attempt limiting.
For demo/teaching purposes only - not for production use.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, Optional
from backend.config import settings


# In-memory attempt tracking (resets on server restart)
# In production, use Redis or database
login_attempts: Dict[str, dict] = {}


def authenticate(username: str, password: str, client_ip: str) -> dict:
    """
    Authenticate user with attempt limiting.
    
    Args:
        username: Provided username
        password: Provided password
        client_ip: Client's IP address for tracking attempts
        
    Returns:
        dict with keys:
            - success: bool
            - message: str
            - attempts_remaining: int
    """
    # Initialize attempts for this IP if not exists
    if client_ip not in login_attempts:
        login_attempts[client_ip] = {
            "count": 0,
            "locked_until": None,
            "last_attempt": None
        }
    
    attempts = login_attempts[client_ip]
    
    # Check if account is locked
    if attempts["count"] >= settings.max_login_attempts:
        return {
            "success": False,
            "message": "Account locked. Contact system administrator for password reset.",
            "attempts_remaining": 0
        }
    
    # Validate credentials against configured values
    if username == settings.auth_username and password == settings.auth_password:
        # Reset attempts on successful login
        login_attempts[client_ip] = {
            "count": 0,
            "locked_until": None,
            "last_attempt": datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "message": "Login successful",
            "attempts_remaining": settings.max_login_attempts
        }
    else:
        # Increment failed attempts
        attempts["count"] += 1
        attempts["last_attempt"] = datetime.now().isoformat()
        
        remaining = settings.max_login_attempts - attempts["count"]
        
        if remaining <= 0:
            return {
                "success": False,
                "message": "Account locked. Contact system administrator for password reset.",
                "attempts_remaining": 0
            }
        
        return {
            "success": False,
            "message": f"Invalid credentials. {remaining} attempt(s) remaining.",
            "attempts_remaining": remaining
        }


def reset_attempts(client_ip: str) -> bool:
    """
    Reset login attempts for an IP address (admin function).
    
    Args:
        client_ip: IP address to reset
        
    Returns:
        True if reset successful, False if IP not found
    """
    if client_ip in login_attempts:
        login_attempts[client_ip] = {
            "count": 0,
            "locked_until": None,
            "last_attempt": None
        }
        return True
    return False


def get_attempt_status(client_ip: str) -> dict:
    """
    Get current attempt status for an IP.
    
    Args:
        client_ip: IP address to check
        
    Returns:
        dict with attempt information
    """
    if client_ip not in login_attempts:
        return {
            "attempts_used": 0,
            "attempts_remaining": settings.max_login_attempts,
            "is_locked": False,
            "last_attempt": None
        }
    
    attempts = login_attempts[client_ip]
    return {
        "attempts_used": attempts["count"],
        "attempts_remaining": max(0, settings.max_login_attempts - attempts["count"]),
        "is_locked": attempts["count"] >= settings.max_login_attempts,
        "last_attempt": attempts["last_attempt"]
    }


def clear_all_attempts() -> int:
    """
    Clear all login attempts (admin function).
    
    Returns:
        Number of entries cleared
    """
    count = len(login_attempts)
    login_attempts.clear()
    return count
