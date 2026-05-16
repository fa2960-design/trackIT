"""Authentication workflows for Streamlit session-backed users."""

import sqlite3
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple

from database import queries
from utils.security import (
    generate_session_token,
    hash_password,
    hash_session_token,
    verify_password,
)


def register_user(
    name: str,
    email: str,
    password: str,
    university: str = "",
) -> Tuple[bool, str, Optional[Dict]]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters.", None
    if "@" not in email:
        return False, "Please enter a valid student email address.", None

    try:
        user_id = queries.create_user(name, email, hash_password(password), university)
        user = queries.get_user_by_id(user_id)
        return True, "Account created. Welcome to trackIT.", user
    except sqlite3.IntegrityError:
        return False, "An account with that email already exists.", None


def authenticate_user(email: str, password: str) -> Tuple[bool, str, Optional[Dict]]:
    user = queries.get_user_by_email(email)
    if not user or not verify_password(password, user["password_hash"]):
        return False, "Invalid email or password.", None

    queries.update_last_login(user["id"])
    return True, "Logged in successfully.", user


def create_remember_session(user_id: int) -> str:
    """Create a persistent login token that lasts for 30 days."""
    token = generate_session_token()
    expires_at = (datetime.utcnow() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
    queries.create_user_session(user_id, hash_session_token(token), expires_at)
    return token


def restore_user_from_token(token: str) -> Optional[Dict]:
    if not token:
        return None
    queries.delete_expired_sessions()
    return queries.get_user_by_session_token(hash_session_token(token))


def logout_remember_session(token: str) -> None:
    if token:
        queries.delete_user_session(hash_session_token(token))
