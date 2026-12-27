@echo off
cd /d "%~dp0.."
if not exist logs mkdir logs
".venv\Scripts\python.exe" -m src.run_pipeline >> "logs\scheduler.log" 2>&1