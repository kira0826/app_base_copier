"""Genera el proyecto de prueba desde el árbol de trabajo de esta plantilla.

Uso: python scripts/gen.py [--with-example] [DESTINO]   (por defecto: ../_generated/base)
  --with-example  genera también la entidad Estudiante de examples/estudiante.yml
La plantilla se pasa como ruta absoluta a propósito: `copier update` resuelve _src_path desde las respuestas.
"""

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
COPY = [sys.executable, "-m", "copier", "copy", "--trust", "--defaults", "--overwrite", "--vcs-ref", "HEAD"]


def main(args: list[str]) -> int:
    with_example = "--with-example" in args
    rest = [arg for arg in args if arg != "--with-example"]
    out = Path(rest[0]).resolve() if rest else REPO.parent / "_generated" / "base"
    project = [*COPY, "--data", "project_name=Base", "--data", "app_path=/app_path", str(REPO), str(out)]
    if subprocess.run(project, cwd=REPO, check=False).returncode:
        return 1
    if with_example:
        entity = [*COPY, "--data-file", str(REPO / "examples" / "estudiante.yml"), str(REPO), str(out)]
        if subprocess.run(entity, cwd=REPO, check=False).returncode:
            return 1
    print(f"Generado: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
