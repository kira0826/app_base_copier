import pytest
from django.core.exceptions import ImproperlyConfigured

from config.env import require


def test_require_uses_dev_default_in_dev(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DJANGO_ENV", "dev")
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    assert require("DB_PASSWORD", "oracle") == "oracle"


def test_require_fails_outside_dev(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DJANGO_ENV", "prod")
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    with pytest.raises(ImproperlyConfigured, match="DB_PASSWORD"):
        require("DB_PASSWORD", "oracle")


def test_require_prefers_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DJANGO_ENV", "prod")
    monkeypatch.setenv("DB_PASSWORD", "from-env")
    assert require("DB_PASSWORD", "oracle") == "from-env"
