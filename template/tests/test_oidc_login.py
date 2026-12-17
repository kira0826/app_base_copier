from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest
import responses
from django.contrib.sessions.backends.db import SessionStore
from django.test import Client, RequestFactory, override_settings

from app.core.security.oidc import complete_login
from app.core.security.principal import principal_from_session
from app.core.security.tokens import load_tokens
from config.project import APP_PATH


def _authorize_query(client: Client) -> dict[str, list[str]]:
    response = client.get(f"{APP_PATH}/oauth2/authorization/oidc")
    assert response.status_code == 302
    location = urlparse(response["Location"])
    assert location.path.endswith("/protocol/openid-connect/auth")
    return parse_qs(location.query)


@pytest.mark.django_db
def test_authorize_redirects_with_pkce(client: Client, idp: responses.RequestsMock) -> None:
    query = _authorize_query(client)
    assert query["client_id"] == ["web_app"]
    assert query["code_challenge_method"] == ["S256"]
    assert query["code_challenge"][0]
    assert query["redirect_uri"][0] == f"http://localhost:8080{APP_PATH}/login/oauth2/code/oidc"
    assert query["scope"] == ["openid"]


@pytest.mark.django_db
@override_settings(OIDC_USE_PKCE=False)
def test_authorize_without_pkce_when_disabled(client: Client, idp: responses.RequestsMock) -> None:
    query = _authorize_query(client)
    assert "code_challenge" not in query


@pytest.mark.django_db
def test_complete_login_uses_db_authorities_only(rf: RequestFactory) -> None:
    request = rf.get("/")
    request.session = SessionStore()
    request.session["before"] = True
    request.session.save()
    old_key = request.session.session_key
    token: dict[str, Any] = {
        "access_token": "a",
        "refresh_token": "r",
        "id_token": "i",
        "expires_at": 2000,
        "userinfo": {"sub": "admin", "roles": ["ROLE_EXTRA"]},
    }

    principal = complete_login(request, token)

    assert principal.login == "admin"
    assert principal.authorities == {"ROLE_USER", "ROLE_ADMIN"}
    assert principal.via == "session"
    assert request.session.session_key != old_key
    assert principal_from_session(request.session) == principal
    stored = load_tokens(request.session)
    assert stored is not None and stored.access_token == "a"


@pytest.mark.django_db
def test_callback_with_bad_state_is_rejected(client: Client, idp: responses.RequestsMock) -> None:
    response = client.get(f"{APP_PATH}/login/oauth2/code/oidc?code=x&state=forged")
    assert response.status_code == 401
