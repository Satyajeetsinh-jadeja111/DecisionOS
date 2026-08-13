"""Security primitives: Argon2id password hashing, JWT, and opaque tokens.

No secrets are logged. The JWT secret and all token material come from settings
(``SecretStr``) / the secret store.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import secrets
import uuid
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.core.config import get_settings

_hasher = PasswordHasher()

ACCESS_TOKEN_TYPE = "access"


def now_utc() -> dt.datetime:
    return dt.datetime.now(tz=dt.timezone.utc)


# --- Passwords (Argon2id) ---
def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False
    except Exception:
        return False


# --- JWT access tokens ---
def create_access_token(*, user_id: uuid.UUID, org_id: uuid.UUID, role: str) -> str:
    settings = get_settings()
    issued = now_utc()
    claims: dict[str, Any] = {
        "sub": str(user_id),
        "org": str(org_id),
        "role": role,
        "type": ACCESS_TOKEN_TYPE,
        "jti": uuid.uuid4().hex,
        "iat": int(issued.timestamp()),
        "exp": int((issued + dt.timedelta(seconds=settings.access_token_ttl_seconds)).timestamp()),
    }
    return jwt.encode(
        claims, settings.jwt_secret.get_secret_value(), algorithm=settings.jwt_algorithm
    )


STREAM_TOKEN_TYPE = "stream"


def create_stream_token(*, run_id: uuid.UUID, org_id: uuid.UUID) -> str:
    """Short-lived, single-run signed token for SSE ([11 §11.3]). Not PII."""
    settings = get_settings()
    issued = now_utc()
    claims: dict[str, Any] = {
        "run": str(run_id),
        "org": str(org_id),
        "type": STREAM_TOKEN_TYPE,
        "iat": int(issued.timestamp()),
        "exp": int((issued + dt.timedelta(seconds=settings.stream_token_ttl_seconds)).timestamp()),
    }
    return jwt.encode(
        claims, settings.jwt_secret.get_secret_value(), algorithm=settings.jwt_algorithm
    )


def decode_stream_token(token: str) -> dict[str, Any]:
    """Decode + validate a stream token. Raises ``jwt.PyJWTError`` on failure."""
    settings = get_settings()
    claims: dict[str, Any] = jwt.decode(
        token,
        settings.jwt_secret.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={"require": ["exp", "run", "org"]},
    )
    if claims.get("type") != STREAM_TOKEN_TYPE:
        raise jwt.InvalidTokenError("wrong token type")
    return claims


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode + validate signature/expiry. Raises ``jwt.PyJWTError`` on failure."""
    settings = get_settings()
    claims: dict[str, Any] = jwt.decode(
        token,
        settings.jwt_secret.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={"require": ["exp", "sub", "org", "role"]},
    )
    if claims.get("type") != ACCESS_TOKEN_TYPE:
        raise jwt.InvalidTokenError("wrong token type")
    return claims


# --- Opaque refresh tokens (stored only as a hash) ---
def generate_refresh_token() -> tuple[str, str]:
    """Return (raw_token, sha256_hash). Only the hash is persisted."""
    raw = secrets.token_urlsafe(48)
    return raw, hash_token(raw)


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


# --- CSRF (double-submit token) ---
def generate_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def csrf_tokens_match(cookie_value: str | None, header_value: str | None) -> bool:
    if not cookie_value or not header_value:
        return False
    return hmac.compare_digest(cookie_value, header_value)
