#!/usr/bin/env bash
# Run: start the interactive app at http://localhost:8501
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
exec "$PY" -m streamlit run app/streamlit_app.py
