#!/usr/bin/env bash
# Setup: create a virtual environment and install pinned dependencies.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r requirements-dev.txt
echo "Setup complete. Next: bash scripts/run.sh"
