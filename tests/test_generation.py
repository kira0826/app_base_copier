from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

import copier
import pytest
import yaml
from copier.errors import CopierError

REPO = Path(__file__).resolve().parent.parent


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


@pytest.mark.slow
def test_generated_project_passes_quality_gates(generate) -> None:
    project: Path = generate()
    copier.run_copy(str(REPO), project, data=_example(), defaults=True, unsafe=True, vcs_ref="HEAD", quiet=True,
                    overwrite=True)
    for command in (["ruff", "check", "."], ["mypy", "app", "config"], ["lint-imports"]):
        result = subprocess.run(["uv", "run", "--quiet", *command], cwd=project, capture_output=True, text=True)
        assert result.returncode == 0, f"{command}: {result.stdout}{result.stderr}"
    assert (project / "AGENTS.md").is_file()
    assert (project / "CLAUDE.md").read_text(encoding="utf-8").strip() == "@AGENTS.md"


def _example() -> dict[str, object]:
    data: dict[str, object] = yaml.safe_load((REPO / "examples/estudiante.yml").read_text(encoding="utf-8"))
    return data


def test_generated_tests_do_not_assume_the_base_project(generate) -> None:
    """The project's own suite must pass for any name/app_path, so it reads them from config.project."""
    project: Path = generate(project_name="Mi Portal", app_path="/mi_portal")
    for path in (project / "tests").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert "app_path" not in text, path
        assert "X-baseApp" not in text, path


def test_project_name_rejects_pipe(generate) -> None:
    """The browser title is "<page> | <project>": a pipe in the name would be cut there."""
    with pytest.raises((CopierError, ValueError), match="project_name"):
        generate(project_name="Portal | Icesi", project_slug="portal_icesi")


def test_interactive_project_creation_asks_only_project_questions(tmp_path: Path, monkeypatch) -> None:
    """`copier copy` without --defaults: no entity question, and the name starts empty instead of failing."""
    asked: list[str] = []

    def answer(questions: list[dict[str, Any]], answers: dict[str, Any]) -> dict[str, Any]:
        if not questions[0]["when"](answers):  # hidden questions also get here; questionary skips them
            return answers
        name = questions[0]["name"]
        asked.append(name)
        return {name: "Portal Guia" if name == "project_name" else answers[name]}

    monkeypatch.setattr("copier._main.unsafe_prompt", answer)
    dest = tmp_path / "project"
    copier.run_copy(str(REPO), dest, unsafe=True, vcs_ref="HEAD", quiet=True)

    assert asked == ["project_name", "project_slug", "app_path", "profile", "usa_banner", "server_port"]
    assert yaml.safe_load((dest / ".copier-answers.yml").read_text())["project_name"] == "Portal Guia"


def test_project_name_is_required(tmp_path: Path) -> None:
    with pytest.raises((CopierError, ValueError)):
        copier.run_copy(str(REPO), tmp_path / "project", defaults=True, unsafe=True, vcs_ref="HEAD", quiet=True)


def test_keycloak_login_shows_the_project_name(generate) -> None:
    project: Path = generate(project_name='Mi "Portal" <Icesi>', project_slug="mi_portal")
    realm = json.loads((project / "docker/realm-config/jhipster-realm.json").read_text(encoding="utf-8"))
    assert realm["displayName"] == 'Mi "Portal" <Icesi>'
    assert realm["displayNameHtml"] == '<div class="kc-logo-text"><span>Mi &#34;Portal&#34; &lt;Icesi&gt;</span></div>'
    assert realm["realm"] == "jhipster"  # issuer path shared with app_base_jh and WSO2: unchanged
