#!/usr/bin/env bash
# Data: download Census inputs and rebuild data/sample/*.csv.
# Needs CENSUS_API_KEY in .env (copy .env.example). Free key:
# https://api.census.gov/data/key_signup.html
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
PYTHONPATH=src exec "$PY" -m housing_sim.acquire "$@"
