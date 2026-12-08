#!/usr/bin/env bash
# Same checks as CI (.github/workflows/ci.yml), run locally.
# Needs Postgres running: docker compose up -d
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> ruff check"
uv run ruff check .
echo "==> ruff format --check"
uv run ruff format --check .
echo "==> pytest"
uv run pytest -q
echo "All checks passed."
