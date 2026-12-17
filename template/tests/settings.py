"""Settings for pytest: the dev environment unless the caller sets DJANGO_ENV (config.env defaults to prod)."""

import os

os.environ.setdefault("DJANGO_ENV", "dev")

from config.settings import *  # noqa: E402, F403
