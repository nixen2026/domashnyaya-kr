@echo off
setlocal
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" -X utf8 "%~dp0src\main.py" %*
    exit /b
)
python -X utf8 "%~dp0src\main.py" %*
exit /b
