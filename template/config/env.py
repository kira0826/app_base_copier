"""Environment access. Outside DJANGO_ENV=dev a missing setting fails closed (no insecure defaults).

DJANGO_ENV defaults to prod: a deployment that forgets it gets the strict settings, never the dev ones.
Local development sets DJANGO_ENV=dev in .env; pytest sets it in tests/settings.py.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


def load_dotenv(path: Path) -> None:
    """Load KEY=VALUE lines from a local .env without overriding real environment variables."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def django_env() -> str:
    return os.environ.get("DJANGO_ENV", "prod")


def require(name: str, dev_default: str | None = None) -> str:
    value = os.environ.get(name)
    if value:
        return value
    if django_env() == "dev" and dev_default is not None:
        return dev_default
    raise ImproperlyConfigured(f"Missing required setting {name}")
