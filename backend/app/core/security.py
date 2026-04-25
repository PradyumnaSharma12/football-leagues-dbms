"""
security.py — Password hashing and JWT utilities.

Uses bcrypt directly (not via passlib) to avoid passlib's 72-byte
guard error. SHA-256 pre-hashing ensures any-length passwords work.
"""
import base64
import hashlib
from datetime import datetime, timedelta
from typing import Optional

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings


# ── Password hashing ──────────────────────────────────────────────────────────

def _prepare(password: str) -> bytes:
    """
    SHA-256 pre-hash → base64 encode.

    bcrypt has a hard 72-byte input limit. Any password longer than 72 bytes
    either gets silently truncated (old bcrypt behaviour) or raises an error
    (passlib >= 1.7.4 behaviour — the error you are seeing).

    Fix: hash the password with SHA-256 first. The output is always exactly
    32 bytes (44 chars as base64) — well within bcrypt's limit — while
    preserving full collision resistance for arbitrarily long passwords.

    Key properties:
      • Input length 1–∞  →  output always 44 bytes
      • 'a'*72 and 'a'*73 produce DIFFERENT digests (old bug is gone)
      • Unicode passwords are handled via UTF-8 encoding before hashing
      • PBKDF2/bcrypt still does the slow key-stretching on the digest
    """
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return base64.b64encode(digest)   # 44 bytes, always ≤ 72-byte bcrypt limit


def get_password_hash(password: str) -> str:
    """Hash a password. Safe for any length and any Unicode input."""
    hashed = bcrypt.hashpw(_prepare(password), bcrypt.gensalt(rounds=12))
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain-text password against a stored bcrypt hash.

    Tries the pre-hashed path first. Falls back to the legacy path
    (direct bcrypt, first 72 bytes) so any passwords stored before
    this fix was applied still work without a forced reset.
    """
    hashed_bytes = hashed_password.encode("utf-8")

    # Primary path: password was stored with SHA-256 pre-hash (this fix)
    try:
        if bcrypt.checkpw(_prepare(plain_password), hashed_bytes):
            return True
    except Exception:
        pass

    # Legacy fallback: password was stored directly via passlib (pre-fix)
    try:
        if bcrypt.checkpw(plain_password.encode("utf-8")[:72], hashed_bytes):
            return True
    except Exception:
        pass

    return False


# ── JWT ───────────────────────────────────────────────────────────────────────

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
