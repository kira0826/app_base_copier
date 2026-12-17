import pytest
from django.test import Client

from config.project import APP_PATH
from tests.support import login_session


@pytest.mark.django_db
def test_account_for_admin_session(client: Client) -> None:
    login_session(client, "admin")
    response = client.get(f"{APP_PATH}/api/account")
    assert response.status_code == 200
    body = response.json()
    assert body["login"] == "admin"
    assert body["code"] == "A00000001"
    assert body["fullName"] == "Administrador"
    assert body["authorities"] == ["ROLE_ADMIN", "ROLE_USER"]
    assert body["activated"] is True
    assert body["langKey"] == "es"
    assert body["photo"] is None


@pytest.mark.django_db
def test_account_lang_key_from_attributes(client: Client) -> None:
    login_session(client, "admin", {"langKey": "en"})
    assert client.get(f"{APP_PATH}/api/account").json()["langKey"] == "en"


@pytest.mark.django_db
def test_account_for_unknown_user(client: Client) -> None:
    login_session(client, "nadie")
    response = client.get(f"{APP_PATH}/api/account")
    assert response.status_code == 200
    body = response.json()
    assert body["authorities"] == ["ROLE_USER"]
    assert body["code"] in ("", None)
    assert body["fullName"] == ""
    assert body["photo"] is None


@pytest.mark.django_db
def test_account_requires_authentication(client: Client) -> None:
    assert client.get(f"{APP_PATH}/api/account").status_code == 401


@pytest.mark.django_db
def test_authenticate_endpoint(client: Client) -> None:
    assert client.get(f"{APP_PATH}/api/authenticate").status_code == 401
    login_session(client, "admin")
    assert client.get(f"{APP_PATH}/api/authenticate").status_code == 204


@pytest.mark.django_db
def test_auth_info(client: Client) -> None:
    response = client.get(f"{APP_PATH}/api/auth-info")
    assert response.status_code == 200
    assert response.json() == {"issuer": "http://localhost:9080/realms/jhipster", "clientId": "web_app"}


@pytest.mark.django_db
def test_corrupt_session_is_treated_as_anonymous(client: Client) -> None:
    login_session(client, "admin")
    session = client.session
    session["principal"] = "garbage"
    session.save()
    assert client.get(f"{APP_PATH}/api/account").status_code == 401
