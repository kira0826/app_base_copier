"""Steps of the `poe` tasks (pyproject.toml) and of project creation, in Python so they also run on Windows.

Only the standard library is imported at the top: `bootstrap` is run by Copier's own Python right after
`copier copy`, before the project has a virtual environment.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# Copier may run inside another virtual environment: uv must use the one of this project.
ENV = {name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"}


def _run(*command: str) -> bool:
    print(f"> {' '.join(command)}", flush=True)
    return subprocess.run(command, cwd=ROOT, env=ENV).returncode == 0  # noqa: S603


def _git(*args: str) -> str:
    """Output of a git command, empty when it fails (not a repository, value not set...)."""
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)  # noqa: S603, S607
    return result.stdout.strip() if result.returncode == 0 else ""


def env() -> int:
    """Create .env from the example; an existing one is never touched."""
    if (ROOT / ".env").exists():
        print(".env already exists, kept as is")
    else:
        shutil.copyfile(ROOT / ".env.example", ROOT / ".env")
        print("Created .env from .env.example")
    return 0


def hooks() -> int:
    """Install the git hooks of .pre-commit-config.yaml, only where that cannot touch anything else.

    Skipped (with the reason, not as an error) without git, inside another repository, or when the
    repository already sends its hooks elsewhere. Hooks that already exist are kept: pre-commit runs them too.
    """
    if shutil.which("git") is None:
        print("Git hooks not installed: git is not on the PATH. Later: uv run poe hooks")
        return 0
    top = _git("rev-parse", "--show-toplevel")
    if not top:
        if not _run("git", "init"):
            return 1
    elif Path(top).resolve() != ROOT:
        print(f"Git hooks not installed: the project is inside another repository ({top}), whose hooks are its own")
        return 0
    if hooks_path := _git("config", "--get", "core.hooksPath"):
        print(f"Git hooks not installed: core.hooksPath is set ({hooks_path}); add pre-commit to those hooks")
        return 0
    return 0 if _run("uv", "run", "pre-commit", "install") else 1


def bootstrap() -> int:
    """After `copier copy`: .env, dependencies and git hooks.

    It never fails the generation: what could not be done is listed with the command that does it.
    """
    pending: list[str] = []
    env()
    has_uv = shutil.which("uv") is not None
    if not has_uv:
        pending.append("install uv (https://docs.astral.sh/uv/), then: uv sync && uv run poe hooks")
    elif not _run("uv", "sync"):
        has_uv = False
        pending.append("uv sync && uv run poe hooks")
    if (ROOT / "package.json").is_file():
        pnpm = shutil.which("pnpm")  # the full path: on Windows it is pnpm.cmd, which needs it to be started
        if pnpm is None:
            pending.append("install Node and pnpm (versions in package.json), then: pnpm install")
        elif not _run(pnpm, "install"):
            pending.append("pnpm install")
    if has_uv and hooks() != 0:
        pending.append("uv run poe hooks")
    print()
    if pending:
        print("The project was created. Still to do by hand:")
        for step in pending:
            print(f"  - {step}")
    else:
        print("Dependencies installed.")
    print("Next: uv run poe setup (containers, database and build). See README.md.")
    return 0


def entity(data_file: str) -> int:
    """Generate an entity from the same template this project came from."""
    import yaml  # installed with poethepoet

    answers = yaml.safe_load((ROOT / ".copier-answers.yml").read_text(encoding="utf-8"))
    command = ["uvx", "copier@9.19.1", "copy", "--trust", "--defaults", "--data-file", str(Path(data_file).resolve())]
    return subprocess.run([*command, answers["_src_path"], "."], cwd=ROOT).returncode  # noqa: S603


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["env"]:
            sys.exit(env())
        case ["hooks"]:
            sys.exit(hooks())
        case ["bootstrap"]:
            sys.exit(bootstrap())
        case ["entity", data_file]:
            sys.exit(entity(data_file))
        case _:
            sys.exit("usage: python scripts/tasks.py env | hooks | bootstrap | entity <file.yml>")
