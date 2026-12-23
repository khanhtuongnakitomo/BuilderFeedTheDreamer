@echo off
setlocal
where uv >nul 2>&1
if errorlevel 1 (
    echo Install uv first: https://docs.astral.sh/uv/getting-started/installation/ 1>&2
    exit /b 1
)
if not defined UV_PYTHON_INSTALL_DIR set "UV_PYTHON_INSTALL_DIR=%~dp0.venv\python"
set "PYTHONUTF8=1"
uv run --no-project --no-env-file --python 3.12 "%~dp0scripts\setup.py"
exit /b %ERRORLEVEL%
