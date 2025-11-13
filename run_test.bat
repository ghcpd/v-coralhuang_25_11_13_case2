@echo off
REM run_test.bat - Run pytest test suite on Windows

setlocal enabledelayedexpansion

REM Get the script directory
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Check for .venv
if exist ".venv" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo WARNING: .venv not found. Make sure Python dependencies are installed.
    echo Run run_test.bat --setup first to set up the environment.
)

echo.
echo === Running pytest test suite ===
echo.

REM Run pytest
python -m pytest tests\ -v --tb=short

set TEST_EXIT_CODE=!ERRORLEVEL!

echo.
if !TEST_EXIT_CODE! equ 0 (
    echo === All tests passed! ===
) else (
    echo === Some tests failed. See output above. ===
)

exit /b !TEST_EXIT_CODE!
