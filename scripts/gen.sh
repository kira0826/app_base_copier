#!/usr/bin/env bash
# Generate the default project from the working tree of this template.
# Usage: scripts/gen.sh [OUT]   (default: ../_generated/base)
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:-$REPO/../_generated/base}"
cd "$REPO"
uv run copier copy --trust --defaults --overwrite --vcs-ref HEAD \
  --data project_name=Base --data app_path=/app_path \
  "$REPO" "$OUT"
echo "Generated: $(cd "$OUT" && pwd)"
