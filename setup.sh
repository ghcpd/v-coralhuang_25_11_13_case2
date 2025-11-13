#!/usr/bin/env bash
set -euo pipefail

# Create a virtualenv in .venv
python -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Environment ready. Activate with: source .venv/bin/activate"
