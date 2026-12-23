"""Formats the files of one generated entity with the project's ruff and prettier.

Usage: python scripts/format_entity.py <snake_name> <kebab-name> <camelName>
Run by `copier copy`/`copier update` after an entity is generated, with Copier's own Python: only the
standard library, and the same on Linux, macOS and Windows. A tool that is not installed is skipped.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(snake: str, kebab: str, camel: str) -> int:
    ruff = ROOT / ".venv" / ("Scripts/ruff.exe" if os.name == "nt" else "bin/ruff")
    if ruff.is_file():
        backend = [f"app/entities/{snake}", f"tests/entities/test_{snake}_api.py"]
        # What `check --fix` cannot fix is reported by the git hooks; it must not stop the formatting.
        subprocess.run([str(ruff), "check", "--fix", "--quiet", "--force-exclude", *backend], cwd=ROOT)  # noqa: S603
        if subprocess.run([str(ruff), "format", "--quiet", "--force-exclude", *backend], cwd=ROOT).returncode:  # noqa: S603
            return 1

    pnpm = shutil.which("pnpm")
    if pnpm and (ROOT / "node_modules").is_dir() and (ROOT / "frontend/app/entities" / kebab).is_dir():
        frontend = [
            f"frontend/app/entities/{kebab}",
            f"frontend/i18n/es/{camel}.json",
            f"frontend/i18n/en/{camel}.json",
            f"tests/e2e/entities/{kebab}.spec.ts",
        ]
        command = [pnpm, "exec", "prettier", "--write", "--log-level", "warn", *frontend]
        return subprocess.run(command, cwd=ROOT).returncode  # noqa: S603
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: python scripts/format_entity.py <snake_name> <kebab-name> <camelName>")
    sys.exit(main(*sys.argv[1:]))
