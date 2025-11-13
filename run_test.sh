#!/usr/bin/env bash
set -euo pipefail

PYENV_DIR=".venv"
if [ -d "$PYENV_DIR" ]; then
  source $PYENV_DIR/bin/activate
fi

pytest -q
