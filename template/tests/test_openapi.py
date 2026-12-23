from io import StringIO

import pytest
from django.core.management import call_command
from django.test import Client

from config.project import APP_PATH
from tests.support import login_session

SCHEMA_URL = f"{APP_PATH}/v3/api-docs"
SWAGGER_URL = f"{APP_PATH}/swagger-ui"


def test_schema_is_valid_and_complete() -> None:
    """Fails on any endpoint drf-spectacular cannot describe (a view without @extend_schema, for instance)."""
    call_command("spectacular", "--validate", "--fail-on-warn", "--urlconf", "config.urls", stdout=StringIO())


@pytest.mark.django_db
def test_schema_lists_the_api_for_administrators(client: Client) -> None:
    login_session(client, "admin", authorities=frozenset({"ROLE_ADMIN"}))
    response = client.get(SCHEMA_URL, {"format": "json"})
    assert response.status_code == 200
    schema = response.json()
    assert f"{APP_PATH}/api/account" in schema["paths"]
    assert set(schema["components"]["securitySchemes"]) == {"bearerJwt", "oidcSession"}


@pytest.mark.django_db
def test_docs_are_closed_to_everyone_else(client: Client) -> None:
    for url in (SCHEMA_URL, SWAGGER_URL):
        assert client.get(url).status_code == 401
    login_session(client, "user", authorities=frozenset({"ROLE_USER"}))
    for url in (SCHEMA_URL, SWAGGER_URL):
        assert client.get(url).status_code == 403


@pytest.mark.django_db
def test_swagger_ui_is_served_without_inline_scripts(client: Client) -> None:
    login_session(client, "admin", authorities=frozenset({"ROLE_ADMIN"}))
    page = client.get(SWAGGER_URL)
    assert page.status_code == 200
    html = page.content.decode()
    assert "<script>" not in html  # the Content-Security-Policy would block it
    bundle = f"{APP_PATH}/drf_spectacular_sidecar/swagger-ui-dist/swagger-ui-bundle.js"
    assert bundle in html
    assert client.get(bundle).status_code == 200
