from django.test import Client

from config.project import APP_PATH


def test_health_is_public_and_up(client: Client) -> None:
    response = client.get(f"{APP_PATH}/management/health")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("application/json")
    assert response.json()["status"] == "UP"
