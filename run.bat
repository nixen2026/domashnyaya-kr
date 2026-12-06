@echo off
setlocal
set "CONFIG_PYTHON=python"
if exist "%~dp0.venv\Scripts\python.exe" (
    set "CONFIG_PYTHON=%~dp0.venv\Scripts\python.exe"
)
"%CONFIG_PYTHON%" -X utf8 "%~dp0src\main.py" %*
exit /b %errorlevel%
