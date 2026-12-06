"""Passwordless subset of the reviewed IMS opaque-session primitives."""
import hashlib
import secrets


def new_session_token() -> str:
    return secrets.token_urlsafe(48)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode('utf-8')).hexdigest()
