from __future__ import annotations

import os
from pathlib import Path

import pytest
from copier.errors import CopierError


def test_default_generation_creates_django_project(generate) -> None:
    project: Path = generate()
    assert (project / "manage.py").is_file()
    assert (project / ".copier-answers.yml").is_file()
    values: dict[str, object] = {}
    exec((project / "config" / "project.py").read_text(encoding="utf-8"), values)  # noqa: S102 (generated file)
    assert values["APP_PATH"] == "/app_path"
    assert values["APP_NAME"] == "baseApp"


def test_skill_is_shipped(generate) -> None:
    project: Path = generate()
    assert (project / ".agents/skills/jdl-to-copier/SKILL.md").is_file()
    link = project / ".claude" / "skills"
    assert link.is_symlink()
    assert os.readlink(link) == "../.agents/skills"


def test_app_name_from_multiword_slug(generate) -> None:
    project: Path = generate(project_name="Mi Portal")
    values: dict[str, object] = {}
    exec((project / "config" / "project.py").read_text(encoding="utf-8"), values)  # noqa: S102
    assert values["APP_NAME"] == "miPortalApp"
    assert values["APP_PATH"] == "/app_path"


def test_app_path_validator_rejects_trailing_slash(generate) -> None:
    with pytest.raises((CopierError, ValueError)):
        generate(app_path="/x/")
