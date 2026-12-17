from pathlib import Path
from typing import Any

import pytest
from django.test import Client

from config.project import APP_PATH

INDEX = "<!doctype html><title>fake spa</title>"


@pytest.fixture(autouse=True)
def fake_build(tmp_path: Path, settings: Any) -> Path:
    static = tmp_path / "build" / "static"
    static.mkdir(parents=True)
    (static / "index.html").write_text(INDEX, encoding="utf-8")
    settings.STATIC_ROOT = static
    return static


@pytest.mark.django_db
def test_root_serves_index(client: Client) -> None:
    response = client.get(f"{APP_PATH}/")
    assert response.status_code == 200
    assert response.content.decode() == INDEX
    assert response["Content-Type"].startswith("text/html")
    assert "Content-Security-Policy" in response


@pytest.mark.django_db
def test_client_route_serves_index(client: Client) -> None:
    response = client.get(f"{APP_PATH}/admin/health")
    assert response.status_code == 200
    assert response.content.decode() == INDEX


@pytest.mark.django_db
def test_api_is_not_rewritten(client: Client) -> None:
    assert client.get(f"{APP_PATH}/api/nope").status_code == 401


@pytest.mark.django_db
def test_unknown_api_with_session_is_problem_404(client: Client) -> None:
    from tests.support import login_session

    login_session(client, "admin")
    response = client.get(f"{APP_PATH}/api/nope")
    assert response.status_code == 404
    assert response.json()["message"] == "error.http.404"


@pytest.mark.django_db
def test_dotted_path_is_not_rewritten(client: Client) -> None:
    assert client.get(f"{APP_PATH}/missing.js").status_code == 404


@pytest.mark.django_db
def test_management_and_oauth_paths_are_not_rewritten(client: Client) -> None:
    assert client.get(f"{APP_PATH}/management/nope").status_code == 404
    assert client.get(f"{APP_PATH}/login/nope").status_code == 404


@pytest.mark.django_db
def test_missing_build_is_404(client: Client, fake_build: Path) -> None:
    (fake_build / "index.html").unlink()
    assert client.get(f"{APP_PATH}/").status_code == 404
