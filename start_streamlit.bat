@echo off
REM Opens the Streamlit version of the chatbot (no PHP needed).
cd /d "%~dp0"
if not exist venv (python -m venv venv & call venv\Scripts\python -m pip install -r Model\chatbot\requirements.txt)
call venv\Scripts\python -m streamlit run View\streamlit_app.py
