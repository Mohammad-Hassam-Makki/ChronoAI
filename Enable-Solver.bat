@echo off
cd /d "%~dp0"
python -m pip install --target packages -r solver-requirements.txt
if errorlevel 1 (echo Installation failed. Local repair still works.) else (echo Restart Start.bat to load OR-Tools.)
pause
