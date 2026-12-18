@echo off
setlocal
set "PYTHONUTF8=1"
set "UV_PROJECT_ENVIRONMENT=%~dp0.venv"
set "PYTHONPATH=%~dp0.\07networkx"
if /i "%~1"=="sync" (
    uv sync --locked --project "%~dp0."
    if errorlevel 1 exit /b 1
    exit /b 0
)
uv run --project "%~dp0." --locked python -B "%~dp0tools\learn.py" %*
exit /b %errorlevel%
