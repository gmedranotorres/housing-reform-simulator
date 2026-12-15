#!/usr/bin/env bash
# Test: run the automated test suite (offline; uses tests/fixtures).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
exec "$PY" -m pytest -v
