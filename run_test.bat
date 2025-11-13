@echo off
SET PYENV_DIR=.venv
IF NOT EXIST %PYENV_DIR% (
  python -m venv %PYENV_DIR%
)
call %PYENV_DIR%\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
pytest -q
