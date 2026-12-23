from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import copier
import pytest
import yaml
from copier.errors import CopierError

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples/estudiante.yml"
PROGRAMA: dict[str, Any] = {
    "schema_version": 1,
    "entity": "Programa",
    "pagination": "no",
    "fields": [{"name": "nombre", "type": "String", "validations": {"required": True, "maxlength": 80}}],
}
IGNORE = shutil.ignore_patterns(".git", ".venv", "node_modules", "__pycache__", ".superpowers", "build", ".pytest_cache")


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def _commit_all(cwd: Path, message: str) -> None:
    _git(cwd, "add", "-A")
    _git(cwd, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", message)


@pytest.fixture(scope="module")
def template_repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Committed copy of the working tree: Copier records _commit only for a git repository root."""
    repo = tmp_path_factory.mktemp("tpl") / "app_base_copier"
    shutil.copytree(REPO, repo, ignore=IGNORE, symlinks=True)
    _git(repo, "init", "-q")
    _commit_all(repo, "template")
    return repo


@pytest.fixture
def project(template_repo: Path, tmp_path: Path) -> Path:
    dest = tmp_path / "project"
    copier.run_copy(str(template_repo), dest, data={"project_name": "Base", "app_path": "/app_path"},
                    defaults=True, unsafe=True, quiet=True, skip_tasks=True)
    _git(dest, "init", "-q")
    _commit_all(dest, "project")
    return dest


def _entity(template_repo: Path, project: Path, data: dict[str, Any]) -> None:
    copier.run_copy(str(template_repo), project, data=data, defaults=True, unsafe=True, quiet=True, overwrite=True)


def _example() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))
    return data


def test_entity_files_created(template_repo: Path, project: Path) -> None:
    _entity(template_repo, project, _example())
    for path in (
        "app/entities/estudiante/models.py",
        "app/entities/estudiante/migrations/0001_initial.py",
        "frontend/app/entities/estudiante/index.ts",
        "tests/entities/test_estudiante_api.py",
        ".copier-answers.entity-estudiante.yml",
    ):
        assert (project / path).is_file(), path
    answers = yaml.safe_load((project / ".copier-answers.entity-estudiante.yml").read_text(encoding="utf-8"))
    assert answers["entity"] == "Estudiante"
    assert answers["fields"][0]["name"] == "nombre"
    project_answers = yaml.safe_load((project / ".copier-answers.yml").read_text(encoding="utf-8"))
    assert project_answers["project_name"] == "Base"


def test_out_of_scope_options_rejected(template_repo: Path, project: Path) -> None:
    data = {**_example(), "relationships": [{"kind": "many-to-one", "name": "programa", "target": "Programa"}]}
    with pytest.raises((CopierError, ValueError)):
        _entity(template_repo, project, data)
    assert not (project / "app/entities/estudiante").exists()


def test_unsupported_type_rejected(template_repo: Path, project: Path) -> None:
    data = {**_example(), "fields": [{"name": "foto", "type": "ImageBlob"}]}
    with pytest.raises((CopierError, ValueError)):
        _entity(template_repo, project, data)


def test_regenerating_one_entity_keeps_others(template_repo: Path, project: Path) -> None:
    _entity(template_repo, project, _example())
    _entity(template_repo, project, PROGRAMA)
    _commit_all(project, "entities")
    programa_before = {p: p.read_bytes() for p in (project / "app/entities/programa").rglob("*.py")}
    (template_repo / "entity/template/app/entities/{{ entity_snake }}/services.py.jinja").write_text(
        (template_repo / "entity/template/app/entities/{{ entity_snake }}/services.py.jinja").read_text() + "# v2\n"
    )
    _commit_all(template_repo, "v2")

    copier.run_update(project, answers_file=".copier-answers.entity-estudiante.yml", defaults=True, unsafe=True,
                      quiet=True, overwrite=True)

    assert (project / "app/entities/estudiante/services.py").read_text().endswith("# v2\n")
    assert {p: p.read_bytes() for p in (project / "app/entities/programa").rglob("*.py")} == programa_before


def test_backend_only_project_gets_no_entity_ui(template_repo: Path, tmp_path: Path) -> None:
    dest = tmp_path / "api"
    # The backend profile itself arrives in plan 2; the entity already honours the profile it is given.
    copier.run_copy(str(template_repo), dest, data={"project_name": "Api", "app_path": "/api_path"},
                    defaults=True, unsafe=True, quiet=True, skip_tasks=True)
    _entity(template_repo, dest, {**_example(), "project_profile": "backend"})
    assert (dest / "app/entities/estudiante/views.py").is_file()
    assert (dest / "tests/entities/test_estudiante_api.py").is_file()
    # The project-level backend profile (no frontend/ at all) is plan 2; the entity already skips its UI.
    assert not (dest / "frontend/app/entities/estudiante").exists()
    assert not (dest / "frontend/i18n/es/estudiante.json").exists()
    assert not (dest / "tests/e2e/entities").exists()


def test_format_script_is_a_noop_without_tools(template_repo: Path, project: Path) -> None:
    _entity(template_repo, project, _example())
    result = subprocess.run([sys.executable, "scripts/format_entity.py", "estudiante", "estudiante", "estudiante"],
                            cwd=project, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr


def _field(**overrides: Any) -> dict[str, Any]:
    return {**PROGRAMA, "fields": [{**PROGRAMA["fields"][0], **overrides}]}


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(_field(name="class"), id="python-keyword"),
        pytest.param(_field(name="delete"), id="ts-reserved"),
        pytest.param(_field(name="Nombre"), id="not-camel-case"),
        pytest.param(_field(name='x"y'), id="quote-in-name"),
        pytest.param(_field(column='NOMBRE"); DROP'), id="bad-column"),
        pytest.param({**PROGRAMA, "fields": [PROGRAMA["fields"][0], {"name": "nombre", "type": "Integer"}]}, id="dup-name"),
        pytest.param({**PROGRAMA, "fields": [PROGRAMA["fields"][0], {"name": "otro", "type": "Integer", "column": "NOMBRE"}]},
                     id="dup-column"),
        pytest.param({**PROGRAMA, "entity": "Security"}, id="core-app-label"),
        pytest.param({**PROGRAMA, "entity": "Api"}, id="spa-excluded-prefix"),
    ],
)
def test_invalid_entity_input_rejected(template_repo: Path, project: Path, data: dict[str, Any]) -> None:
    with pytest.raises((CopierError, ValueError)):
        _entity(template_repo, project, data)
    assert not list((project / "app" / "entities").glob("*/models.py"))


def test_multiline_documentation_renders_valid_python(template_repo: Path, project: Path) -> None:
    _entity(template_repo, project, {**_field(documentation="Nombre oficial\ndel programa"),
                                     "documentation": "Programa\nacademico"})
    for path in (project / "app/entities/programa").rglob("*.py"):
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


@pytest.mark.parametrize("data", [{"profile": "backend"}, {"usa_banner": False}])
def test_out_of_scope_project_options_rejected(template_repo: Path, tmp_path: Path, data: dict[str, Any]) -> None:
    with pytest.raises((CopierError, ValueError)):
        copier.run_copy(str(template_repo), tmp_path / "p", data={"project_name": "Base", "app_path": "/app_path", **data},
                        defaults=True, unsafe=True, quiet=True, skip_tasks=True)


def test_field_change_keeps_the_applied_first_migration(template_repo: Path, project: Path) -> None:
    """0001_initial.py is created once; later field changes need `makemigrations`, never a rewritten 0001."""
    _entity(template_repo, project, PROGRAMA)
    _commit_all(project, "programa")
    migration = project / "app/entities/programa/migrations/0001_initial.py"
    before = migration.read_text(encoding="utf-8")
    fields = [*PROGRAMA["fields"], {"name": "codigo", "type": "String", "validations": {"maxlength": 10}}]
    copier.run_update(project, answers_file=".copier-answers.entity-programa.yml", data={"fields": fields},
                      defaults=True, unsafe=True, quiet=True, overwrite=True)
    assert "codigo = models.CharField" in (project / "app/entities/programa/models.py").read_text(encoding="utf-8")
    assert migration.read_text(encoding="utf-8") == before


def test_format_script_never_touches_migrations(template_repo: Path, project: Path) -> None:
    """A migration may already be applied: formatting it on a later `copier update` would rewrite it."""
    _entity(template_repo, project, _example())
    folder, name = ("Scripts", "ruff.exe") if os.name == "nt" else ("bin", "ruff")
    (project / ".venv" / folder).mkdir(parents=True)
    shutil.copy2(Path(sys.executable).parent / name, project / ".venv" / folder / name)
    migration = project / "app/entities/estudiante/migrations/0001_initial.py"
    before = migration.read_text(encoding="utf-8")
    views = project / "app/entities/estudiante/views.py"
    views.write_text(views.read_text(encoding="utf-8") + "\n\n\n\nX=1\n", encoding="utf-8")
    subprocess.run([sys.executable, "scripts/format_entity.py", "estudiante", "estudiante", "estudiante"],
                   cwd=project, check=True, capture_output=True)
    assert views.read_text(encoding="utf-8").endswith("\n\n\nX = 1\n")  # the script did format the entity
    assert migration.read_text(encoding="utf-8") == before


def test_every_field_type_passes_ruff(template_repo: Path, project: Path) -> None:
    """All supported types, required and optional, render lint-clean Python."""
    types = ["String", "Integer", "Long", "BigDecimal", "Boolean", "LocalDate", "Instant"]
    fields = [{"name": f"opt{t}", "type": t} for t in types]
    fields += [{"name": f"req{t}", "type": t, "validations": {"required": True}} for t in types]
    _entity(template_repo, project, {**PROGRAMA, "fields": fields})
    ruff = Path(sys.executable).parent / "ruff"
    result = subprocess.run([str(ruff), "check", "app/entities/programa", "tests/entities"],
                            cwd=project, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
