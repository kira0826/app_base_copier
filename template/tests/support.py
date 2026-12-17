"""Test helpers shared by core and generated entity tests."""

import time
from typing import Any

from django.test import Client

from app.core.security.authorities import get_authorities_by_username
from app.core.security.principal import AppPrincipal, save_principal
from app.core.security.tokens import TokenSet, store_tokens


def login_session(
    client: Client,
    username: str,
    attributes: dict[str, Any] | None = None,
    expires_at: int | None = None,
    authorities: frozenset[str] | None = None,
) -> None:
    """Build the server session exactly as complete_login does, without an identity provider."""
    session = client.session
    principal = AppPrincipal(
        login=username,
        authorities=get_authorities_by_username(username) if authorities is None else authorities,
        attributes={"sub": username, **(attributes or {})},
    )
    save_principal(session, principal)
    store_tokens(
        session,
        TokenSet(
            access_token="access",
            refresh_token="refresh-secret",
            id_token="id-token",
            expires_at=int(time.time()) + 300 if expires_at is None else expires_at,
        ),
    )
    session.save()
