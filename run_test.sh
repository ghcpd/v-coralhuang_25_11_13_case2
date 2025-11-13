#!/usr/bin/env bash
set -euo pipefail

if [ -f ".venv/bin/activate" ]; then
    . .venv/bin/activate
else
    echo "Virtualenv not found. Run ./setup.sh first."
    exit 1
fi

pytest -q "$@"
