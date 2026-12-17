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


def test_env_defaults_to_prod(monkeypatch: pytest.MonkeyPatch) -> None:
    """A deployment that forgets DJANGO_ENV must fail closed, not run with dev defaults."""
    from config.env import django_env

    monkeypatch.delenv("DJANGO_ENV", raising=False)
    assert django_env() == "prod"


def test_allowed_hosts_come_from_environment() -> None:
    import os
    import subprocess
    import sys
    from pathlib import Path

    env = {**os.environ, "DJANGO_ENV": "dev", "ALLOWED_HOSTS": "portal.example.edu,localhost"}
    result = subprocess.run(
        [sys.executable, "-c", "import config.settings as s; print(','.join(s.ALLOWED_HOSTS))"],
        cwd=Path(__file__).resolve().parent.parent,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == "portal.example.edu,localhost"
