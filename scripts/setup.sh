#!/usr/bin/env bash
# Setup: create a virtual environment and install pinned dependencies.
# Needs Python 3.11 or newer. Uses the newest python3.x it can find.
set -euo pipefail
cd "$(dirname "$0")/.."

PY=""
for cand in python3.14 python3.13 python3.12 python3.11 python3; do
  if command -v "$cand" >/dev/null 2>&1 &&
     "$cand" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
    PY="$cand"; break
  fi
done
if [ -z "$PY" ]; then
  echo "ERROR: Python 3.11+ is required (found: $(python3 --version 2>&1))." >&2
  echo "macOS: brew install python@3.13   or download from https://www.python.org/downloads/" >&2
  exit 1
fi

# Recreate the environment if an old one was built with an older Python.
if [ -x .venv/bin/python ] &&
   ! .venv/bin/python -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
  echo "Removing old .venv built with an older Python"
  rm -rf .venv
fi

"$PY" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r requirements-dev.txt
echo "Setup complete ($(.venv/bin/python --version)). Next: bash scripts/run.sh"
