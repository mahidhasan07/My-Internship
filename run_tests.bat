@echo off
REM Runs the automated tests, then the 21-question evaluation (needs Ollama running).
cd /d "%~dp0"
call venv\Scripts\python -m pytest -q tests
call venv\Scripts\python scripts\evaluate.py
pause
