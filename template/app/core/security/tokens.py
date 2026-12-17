"""OIDC tokens kept in the server-side session, encrypted with Fernet (TOKEN_ENCRYPTION_KEY)."""

import json
from dataclasses import asdict, dataclass

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.contrib.sessions.backends.base import SessionBase

SESSION_KEY = "oidc_tokens"


@dataclass(frozen=True)
class TokenSet:
    access_token: str
    refresh_token: str | None
    id_token: str | None
    expires_at: int


def _fernet() -> Fernet:
    return Fernet(settings.TOKEN_ENCRYPTION_KEY.encode())


def store_tokens(session: SessionBase, tokens: TokenSet) -> None:
    session[SESSION_KEY] = _fernet().encrypt(json.dumps(asdict(tokens)).encode()).decode()


def load_tokens(session: SessionBase) -> TokenSet | None:
    """None when absent, tampered or encrypted with another key: treated as no session, never a 500."""
    raw = session.get(SESSION_KEY)
    if not isinstance(raw, str):
        return None
    try:
        data = json.loads(_fernet().decrypt(raw.encode()))
        return TokenSet(
            access_token=str(data["access_token"]),
            refresh_token=data.get("refresh_token"),
            id_token=data.get("id_token"),
            expires_at=int(data["expires_at"]),
        )
    except (InvalidToken, ValueError, KeyError, TypeError):
        return None


def is_expired(tokens: TokenSet, now: int, skew: int = 60) -> bool:
    """Same 1 minute clock skew as OAuth2RefreshTokensWebFilter."""
    return now >= tokens.expires_at - skew
