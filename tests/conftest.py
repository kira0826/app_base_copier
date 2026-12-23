from __future__ import annotations

from pathlib import Path
from typing import Any

import copier
import pytest

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def generate(tmp_path: Path):
    """Render the project template from the working tree (vcs_ref=HEAD includes uncommitted changes)."""

    def _generate(**data: Any) -> Path:
        dest = tmp_path / "project"
        answers = {"project_name": "Base", "app_path": "/app_path", **data}
        copier.run_copy(str(REPO), dest, data=answers, defaults=True, unsafe=True, vcs_ref="HEAD", quiet=True,
                        skip_tasks=True)
        return dest

    return _generate
