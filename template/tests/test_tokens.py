import pytest
from cryptography.fernet import Fernet
from django.contrib.sessions.backends.base import SessionBase
from django.contrib.sessions.backends.signed_cookies import SessionStore
from django.test import override_settings

from app.core.security.tokens import TokenSet, is_expired, load_tokens, store_tokens

TOKENS = TokenSet(access_token="secret-access", refresh_token="secret-refresh", id_token="id-tok", expires_at=1000)


@pytest.fixture
def session() -> SessionBase:
    return SessionStore()


def test_roundtrip(session: SessionBase) -> None:
    store_tokens(session, TOKENS)
    assert load_tokens(session) == TOKENS


def test_session_value_does_not_contain_raw_token(session: SessionBase) -> None:
    store_tokens(session, TOKENS)
    assert "secret-access" not in session["oidc_tokens"]
    assert "secret-refresh" not in session["oidc_tokens"]


def test_missing_tokens_returns_none(session: SessionBase) -> None:
    assert load_tokens(session) is None


def test_tampered_or_other_key_returns_none(session: SessionBase) -> None:
    store_tokens(session, TOKENS)
    good = session["oidc_tokens"]
    session["oidc_tokens"] = good[:-4] + "AAAA"
    assert load_tokens(session) is None
    session["oidc_tokens"] = good
    with override_settings(TOKEN_ENCRYPTION_KEY=Fernet.generate_key().decode()):
        assert load_tokens(session) is None


def test_is_expired_with_skew() -> None:
    assert is_expired(TOKENS, now=941) is True
    assert is_expired(TOKENS, now=939) is False
