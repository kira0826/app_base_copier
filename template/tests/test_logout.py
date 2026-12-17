from urllib.parse import parse_qs, urlparse

import pytest
import responses
from django.test import Client

from config.project import APP_PATH
from tests.conftest import METADATA
from tests.support import login_session


def _logout(client: Client, origin: str | None) -> str:
    headers = {"HTTP_ORIGIN": origin} if origin else {}
    response = client.post(f"{APP_PATH}/api/logout", **headers)  # type: ignore[arg-type]
    assert response.status_code == 200
    url: str = response.json()["logoutUrl"]
    return url


@pytest.mark.django_db
def test_logout_builds_encoded_url_with_allowed_origin(client: Client, idp: responses.RequestsMock) -> None:
    login_session(client, "admin")
    url = _logout(client, "http://localhost:9000")
    assert url.startswith(METADATA["end_session_endpoint"] + "?")
    assert f"post_logout_redirect_uri=http%3A%2F%2Flocalhost%3A9000%2F{APP_PATH[1:]}" in url
    assert parse_qs(urlparse(url).query)["id_token_hint"] == ["id-token"]
    assert "principal" not in client.session
    assert client.get(f"{APP_PATH}/api/account").status_code == 401


@pytest.mark.django_db
def test_logout_ignores_unknown_origin(client: Client, idp: responses.RequestsMock) -> None:
    login_session(client, "admin")
    url = _logout(client, "https://evil.example")
    assert parse_qs(urlparse(url).query)["post_logout_redirect_uri"] == [f"http://localhost:8080{APP_PATH}"]


@pytest.mark.django_db
def test_logout_without_origin_uses_site_url(client: Client, idp: responses.RequestsMock) -> None:
    login_session(client, "admin")
    url = _logout(client, None)
    assert parse_qs(urlparse(url).query)["post_logout_redirect_uri"] == [f"http://localhost:8080{APP_PATH}"]


@pytest.mark.django_db
def test_logout_without_end_session_endpoint(client: Client, idp_without_logout: responses.RequestsMock) -> None:
    login_session(client, "admin")
    assert _logout(client, "http://localhost:9000") == ""
    assert "principal" not in client.session


@pytest.mark.django_db
def test_logout_requires_session(client: Client) -> None:
    assert client.post(f"{APP_PATH}/api/logout").status_code == 401


@pytest.mark.django_db
def test_logout_when_idp_is_unreachable_still_ends_the_session(client: Client) -> None:
    from tests.conftest import ISSUER

    login_session(client, "admin")
    with responses.RequestsMock() as mock:
        mock.get(f"{ISSUER}/.well-known/openid-configuration", status=503)
        assert _logout(client, None) == ""
    assert "principal" not in client.session
    assert client.get(f"{APP_PATH}/api/account").status_code == 401
