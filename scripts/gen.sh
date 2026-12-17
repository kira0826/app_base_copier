#!/usr/bin/env bash
# Generate the default project from the working tree of this template.
# Usage: scripts/gen.sh [--with-example] [OUT]   (default OUT: ../_generated/base)
#   --with-example  also generate the Estudiante entity from examples/estudiante.yml
# REPO is an absolute path on purpose: `copier update` resolves _src_path from the answers file.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WITH_EXAMPLE=false
if [[ "${1:-}" == "--with-example" ]]; then
  WITH_EXAMPLE=true
  shift
fi
OUT="${1:-$REPO/../_generated/base}"
cd "$REPO"
uv run copier copy --trust --defaults --overwrite --vcs-ref HEAD \
  --data project_name=Base --data app_path=/app_path \
  "$REPO" "$OUT"
if [[ "$WITH_EXAMPLE" == true ]]; then
  uv run copier copy --trust --defaults --overwrite --vcs-ref HEAD \
    --data-file "$REPO/examples/estudiante.yml" \
    "$REPO" "$OUT"
fi
echo "Generated: $(cd "$OUT" && pwd)"
