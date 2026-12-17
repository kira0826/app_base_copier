from typing import Any

import pytest
from django.test import Client

from app.core.errors.alerts import alert_headers
from config.project import APP_NAME, APP_PATH, I18N_PREFIX
from tests.support import login_session

PROBLEM = "urn:problem-type"


@pytest.fixture
def user_client(client: Client) -> Client:
    login_session(client, "admin")
    return client


@pytest.mark.django_db
def test_validation_error_shape(user_client: Client) -> None:
    response = user_client.post(f"{APP_PATH}/api/test/sample", {}, content_type="application/json")
    assert response.status_code == 400
    assert response["Content-Type"] == "application/problem+json"
    body = response.json()
    assert body["message"] == "error.validation"
    assert body["type"] == f"{PROBLEM}:constraint-violation"
    assert body["title"] == "Method argument not valid"
    assert body["status"] == 400
    assert body["path"] == f"{APP_PATH}/api/test/sample"
    assert body["fieldErrors"] == [{"objectName": "sample", "field": "name", "message": "NotNull"}]


@pytest.mark.django_db
def test_not_found_shape(user_client: Client) -> None:
    response = user_client.get(f"{APP_PATH}/api/test/not-found")
    assert response.status_code == 404
    body = response.json()
    assert body["message"] == "error.http.404"
    assert body["type"] == f"{PROBLEM}:problem-with-message"
    assert body["title"] == "Not Found"
    assert body["path"] == f"{APP_PATH}/api/test/not-found"
    assert "fieldErrors" not in body


@pytest.mark.django_db
def test_unauthenticated_is_problem_with_www_authenticate(client: Client) -> None:
    response = client.get(f"{APP_PATH}/api/account")
    assert response.status_code == 401
    assert response["WWW-Authenticate"].startswith("Bearer")
    assert response.json()["message"] == "error.http.401"


@pytest.mark.django_db
def test_unhandled_error_hides_details_in_prod(user_client: Client, settings: Any) -> None:
    settings.DJANGO_ENV = "prod"
    response = user_client.get(f"{APP_PATH}/api/test/boom")
    assert response.status_code == 500
    body = response.json()
    assert body["detail"] == "Internal server error"
    assert body["message"] == "error.http.500"
    assert "app.core.secret" not in response.content.decode()
    assert "RuntimeError" not in response.content.decode()


@pytest.mark.django_db
def test_bad_request_alert(user_client: Client) -> None:
    response = user_client.get(f"{APP_PATH}/api/test/bad-alert")
    assert response.status_code == 400
    assert response[f"X-{APP_NAME}-error"] == "error.idexists"
    assert response[f"X-{APP_NAME}-params"] == "estudiante"
    body = response.json()
    assert body["message"] == "error.idexists"
    assert body["params"] == "estudiante"
    assert body["detail"] == "A new estudiante cannot already have an ID"


def test_alert_headers() -> None:
    assert alert_headers("created", "estudiante", "5") == {
        f"X-{APP_NAME}-alert": f"{I18N_PREFIX}.estudiante.created",
        f"X-{APP_NAME}-params": "5",
    }


def test_alert_key_uses_the_spa_i18n_prefix(monkeypatch: pytest.MonkeyPatch) -> None:
    """The header name follows APP_NAME, but the message key must exist in the SPA translations."""
    from app.core.errors import alerts

    monkeypatch.setattr(alerts, "APP_NAME", "miPortalApp")
    assert alerts.alert_headers("updated", "estudiante", "5") == {
        "X-miPortalApp-alert": "entities.estudiante.updated",
        "X-miPortalApp-params": "5",
    }


def test_entity_messages_live_under_the_entities_prefix() -> None:
    assert I18N_PREFIX == "entities"
