@echo off
if not exist .venv\Scripts\activate (
    python -m venv .venv
    .venv\Scripts\pip.exe install --upgrade pip
    .venv\Scripts\pip.exe install -r requirements.txt
)

call .venv\Scripts\activate
pytest -q %*
