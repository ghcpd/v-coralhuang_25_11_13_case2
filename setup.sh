#!/usr/bin/env bash
set -euo pipefail

# Basic setup script: create venv, install requirements
PYENV_DIR=".venv"
PYTHON=${PYTHON:-python3}

if [ ! -d "$PYENV_DIR" ]; then
  $PYTHON -m venv $PYENV_DIR
fi

source $PYENV_DIR/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Environment ready. Activate with: source $PYENV_DIR/bin/activate"
