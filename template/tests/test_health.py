import pytest
from django.test import Client
from health_check.checks import Database
from health_check.exceptions import ServiceUnavailable

from config.project import APP_PATH

URL = f"{APP_PATH}/management/health"
JSON = {"HTTP_ACCEPT": "application/json"}


@pytest.mark.django_db
def test_health_is_public_and_reports_the_database(client: Client) -> None:
    response = client.get(URL, **JSON)  # type: ignore[arg-type]
    assert response.status_code == 200
    assert response.json() == {"Database(alias='default')": "OK"}


@pytest.mark.django_db
def test_health_has_a_status_page_for_browsers(client: Client) -> None:
    response = client.get(URL, HTTP_ACCEPT="text/html")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/html")


@pytest.mark.django_db
def test_failing_check_answers_500_with_the_reason(client: Client, monkeypatch: pytest.MonkeyPatch) -> None:
    def down(self: Database) -> None:
        raise ServiceUnavailable("database is down")

    monkeypatch.setattr(Database, "run", down)
    response = client.get(URL, **JSON)  # type: ignore[arg-type]
    assert response.status_code == 500
    assert response.json() == {"Database(alias='default')": "Unavailable: database is down"}
