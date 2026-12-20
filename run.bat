@echo off
REM Opens the chatbot in your browser (http://localhost:8501). Ollama must be running.
cd /d "%~dp0"
if not exist venv (echo Run setup.bat first. & pause & exit /b 1)
call venv\Scripts\python -m streamlit run app.py
