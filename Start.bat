@echo off
cd /d "%~dp0"
if not exist server.py (echo Extract the entire ZIP before starting. & pause & exit /b 1)
set "PYTHONPATH=%~dp0packages"
python server.py
if errorlevel 1 pause
