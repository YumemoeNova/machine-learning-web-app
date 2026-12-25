@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv || exit /b 1
    ".venv\Scripts\python.exe" -m pip install --no-cache-dir -r requirements.txt || exit /b 1
)
".venv\Scripts\python.exe" -B run.py
if errorlevel 1 pause
