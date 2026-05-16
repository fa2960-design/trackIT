"""Password hashing helpers using Python standard library primitives."""

import hashlib
import hmac
import secrets


HASH_NAME = "sha256"
ITERATIONS = 120_000
SALT_BYTES = 16


def hash_password(password: str) -> str:
    """Hash a password with PBKDF2 and a per-user salt."""
    salt = secrets.token_hex(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        HASH_NAME,
        password.encode("utf-8"),
        salt.encode("utf-8"),
        ITERATIONS,
    ).hex()
    return f"{HASH_NAME}${ITERATIONS}${salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a candidate password against a stored PBKDF2 hash."""
    try:
        hash_name, iterations, salt, expected_digest = stored_hash.split("$")
        candidate_digest = hashlib.pbkdf2_hmac(
            hash_name,
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations),
        ).hex()
        return hmac.compare_digest(candidate_digest, expected_digest)
    except (ValueError, TypeError):
        return False


def generate_session_token() -> str:
    """Create a high-entropy token for remember-me sessions."""
    return secrets.token_urlsafe(32)


def hash_session_token(token: str) -> str:
    """Hash a session token before storing it in SQLite."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
