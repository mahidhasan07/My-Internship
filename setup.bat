@echo off
REM One-time setup on Windows: Python packages, the Qwen model, the knowledge base and the location database.
REM Needs Python 3.10-3.12 (python.org, tick "Add to PATH") and Ollama (ollama.com/download).
cd /d "%~dp0"
where python >nul 2>nul || (echo Python was not found. Install Python 3.12 and tick "Add Python to PATH". & pause & exit /b 1)
if not exist venv python -m venv venv
call venv\Scripts\python -m pip install --upgrade pip
call venv\Scripts\python -m pip install -r requirements.txt || (echo Package install failed. & pause & exit /b 1)
where ollama >nul 2>nul && (ollama pull qwen2.5:7b) || echo Ollama was not found. Install it from ollama.com, then run: ollama pull qwen2.5:7b
call venv\Scripts\python scripts\build_locations.py
call venv\Scripts\python scripts\build_knowledge_base.py
echo.
echo Setup finished. Double-click run.bat to open the chatbot.
pause
