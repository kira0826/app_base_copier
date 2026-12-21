"""Steps of the `poe` tasks (pyproject.toml) that would otherwise need a shell, so they also run on Windows."""

import shutil
import subprocess
import sys
from pathlib import Path

import yaml  # installed with poethepoet

ROOT = Path(__file__).resolve().parent.parent


def env() -> int:
    """Create .env from the example; an existing one is never touched."""
    if (ROOT / ".env").exists():
        print(".env already exists, kept as is")
    else:
        shutil.copyfile(ROOT / ".env.example", ROOT / ".env")
        print("Created .env from .env.example")
    return 0


def entity(data_file: str) -> int:
    """Generate an entity from the same template this project came from."""
    answers = yaml.safe_load((ROOT / ".copier-answers.yml").read_text(encoding="utf-8"))
    command = ["uvx", "copier@9.19.1", "copy", "--trust", "--defaults", "--data-file", str(Path(data_file).resolve())]
    return subprocess.run([*command, answers["_src_path"], "."], cwd=ROOT).returncode  # noqa: S603


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["env"]:
            sys.exit(env())
        case ["entity", data_file]:
            sys.exit(entity(data_file))
        case _:
            sys.exit("usage: uv run poe entity <file.yml>")
