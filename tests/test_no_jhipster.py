"""The generated SPA is its own implementation on Django: nothing of JHipster or Java survives in it."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import copier
import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples/estudiante.yml"

SPA_GLOBS = (
    "frontend/**/*",
    "package.json",
    ".prettierrc",
    "vite/**/*",
    "pnpmw",
    "pnpmw.cmd",
    "tests/e2e/**/*",
    "eslint.config.js",
    "playwright.config.ts",
    "pnpm-lock.yaml",
)
BACKEND_FILES = ("app/core/errors/handler.py", "config/project.py")
TEXT_SUFFIXES = {"", ".ts", ".tsx", ".js", ".json", ".html", ".scss", ".css", ".txt", ".yaml", ".cmd", ".py"}
ACCOUNT_I18N = ("activate", "password", "register", "reset", "sessions", "settings", "configuration", "logs", "metrics")


def _owned_by(task: int) -> pytest.MarkDecorator:
    return pytest.mark.xfail(strict=True, reason=f"owned by Task {task}")


PATTERNS: list[Any] = [
    pytest.param(r"react-jhipster", SPA_GLOBS, id="react-jhipster", marks=_owned_by(2)),
    pytest.param(r"management/(?!health)|swagger|SwaggerUI|v3/api-docs", SPA_GLOBS, id="admin-actuator", marks=_owned_by(3)),
    pytest.param(r"java hipster|\bjava\b(?!script)|spring", SPA_GLOBS, id="java-text", marks=_owned_by(4)),
    pytest.param(
        r"mvnw|gradle|maven|prettier-plugin-java|generator-jhipster|jhipster-needle|\bjhi?-[a-z]",
        SPA_GLOBS,
        id="build-leftovers",
        marks=_owned_by(4),
    ),
    pytest.param(r"baseApp\.|I18N_PREFIX: Final = \"baseApp\"", (*SPA_GLOBS, *BACKEND_FILES), id="entity-prefix", marks=_owned_by(5)),
    pytest.param(r"jhipster\.tech/problem", (*SPA_GLOBS, *BACKEND_FILES), id="problem-types", marks=_owned_by(5)),
    pytest.param(r"jhipster", SPA_GLOBS, id="any-jhipster", marks=_owned_by(5)),
]


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Base project plus the example entity, rendered from the working tree."""
    dest = tmp_path_factory.mktemp("nojh") / "project"
    common: dict[str, Any] = {"defaults": True, "unsafe": True, "quiet": True, "vcs_ref": "HEAD"}
    copier.run_copy(str(REPO), dest, data={"project_name": "Base", "app_path": "/app_path"}, **common)
    entity = yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))
    copier.run_copy(str(REPO), dest, data=entity, overwrite=True, **common)
    return dest


def _files(root: Path, globs: tuple[str, ...]) -> Iterator[Path]:
    seen: set[Path] = set()
    for pattern in globs:
        for path in sorted(root.glob(pattern)):
            if path.is_file() and path.suffix in TEXT_SUFFIXES and path not in seen and "node_modules" not in path.parts:
                seen.add(path)
                yield path


@pytest.mark.parametrize(("regex", "globs"), PATTERNS)
def test_generated_frontend_has_no(project: Path, regex: str, globs: tuple[str, ...]) -> None:
    compiled = re.compile(regex, re.IGNORECASE)
    hits = [
        f"{path.relative_to(project)}:{number}: {line.strip()[:120]}"
        for path in _files(project, globs)
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1)
        if compiled.search(line)
    ]
    assert not hits, "\n".join(hits[:20])


@_owned_by(4)
def test_generated_frontend_has_no_account_i18n(project: Path) -> None:
    left = [
        f"frontend/i18n/{lang}/{name}.json"
        for lang in ("es", "en")
        for name in ACCOUNT_I18N
        if (project / f"frontend/i18n/{lang}/{name}.json").exists()
    ]
    assert not left, left
