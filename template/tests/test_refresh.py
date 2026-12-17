import logging
import time
from urllib.parse import parse_qs

import pytest
import responses
from django.test import Client

from app.core.security.tokens import load_tokens
from config.project import APP_PATH
from tests.conftest import METADATA
from tests.support import login_session

TOKEN_URL = METADATA["token_endpoint"]


def _token_calls(idp: responses.RequestsMock) -> list[responses.Call]:
    return [c for c in idp.calls if c.request.url == TOKEN_URL]


@pytest.mark.django_db
def test_expired_token_is_refreshed_once(client: Client, idp: responses.RequestsMock) -> None:
    idp.post(TOKEN_URL, json={"access_token": "new-access", "expires_in": 300, "token_type": "Bearer"})
    login_session(client, "admin", expires_at=int(time.time()) - 10)

    assert client.get(f"{APP_PATH}/api/account").status_code == 200

    calls = _token_calls(idp)
    assert len(calls) == 1
    body = parse_qs(str(calls[0].request.body))
    assert body["grant_type"] == ["refresh_token"]
    assert body["refresh_token"] == ["refresh-secret"]
    tokens = load_tokens(client.session)
    assert tokens is not None
    assert tokens.access_token == "new-access"
    assert tokens.refresh_token == "refresh-secret"
    assert tokens.expires_at > time.time()


@pytest.mark.django_db
def test_valid_token_is_not_refreshed(client: Client, idp: responses.RequestsMock) -> None:
    login_session(client, "admin")
    assert client.get(f"{APP_PATH}/api/account").status_code == 200
    assert _token_calls(idp) == []


@pytest.mark.django_db
def test_refresh_failure_keeps_request_authenticated_and_logs(
    client: Client, idp: responses.RequestsMock, caplog: pytest.LogCaptureFixture
) -> None:
    idp.post(TOKEN_URL, status=400, json={"error": "invalid_grant"})
    login_session(client, "admin", expires_at=int(time.time()) - 10)

    with caplog.at_level(logging.WARNING):
        assert client.get(f"{APP_PATH}/api/account").status_code == 200

    warnings = [r for r in caplog.records if r.levelno == logging.WARNING and "refresh failed" in r.getMessage()]
    assert warnings
    assert "refresh-secret" not in caplog.text
