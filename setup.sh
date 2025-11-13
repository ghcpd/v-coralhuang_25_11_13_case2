#!/usr/bin/env bash
set -euo pipefail

if [ -z "${VIRTUAL_ENV:-}" ]; then
    python -m venv .venv
fi

# shellcheck disable=SC1091
. .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

echo "Virtualenv ready. Run ./run_test.sh to execute pytest."
