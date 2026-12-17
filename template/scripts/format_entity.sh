#!/bin/sh
# Formats the files of one generated entity with the project's ruff and prettier.
# Usage: sh scripts/format_entity.sh <snake_name> <kebab-name> <camelName>
# Run by `copier copy`/`copier update` after an entity is generated; skips any tool that is not installed.
set -eu
[ $# -eq 3 ] || { echo "usage: $0 <snake_name> <kebab-name> <camelName>" >&2; exit 2; }
snake=$1
kebab=$2
camel=$3

if [ -x .venv/bin/ruff ]; then
  .venv/bin/ruff check --fix --quiet --force-exclude "app/entities/$snake" "tests/entities/test_${snake}_api.py" || true
  .venv/bin/ruff format --quiet --force-exclude "app/entities/$snake" "tests/entities/test_${snake}_api.py"
fi

if [ -d node_modules ] && [ -d "frontend/app/entities/$kebab" ]; then
  ./pnpmw exec prettier --write --log-level warn \
    "frontend/app/entities/$kebab" "frontend/i18n/es/$camel.json" "frontend/i18n/en/$camel.json" \
    "tests/e2e/entities/$kebab.spec.ts"
fi
