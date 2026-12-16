@echo off
REM One-time setup on Windows: Python packages, the Qwen model, the knowledge base and the location database.
REM Needs Python 3.10-3.12 (python.org, tick "Add to PATH") and Ollama (ollama.com/download).
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 goto :no_python

if not exist venv (
    python -m venv venv
    if errorlevel 1 goto :fail_venv
)

echo.
echo [1/4] Installing Python packages...
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install --upgrade -r requirements.txt
if errorlevel 1 goto :fail_pip

echo.
echo [2/4] Downloading the Qwen model...
where ollama >nul 2>nul
if errorlevel 1 (
    echo WARNING: Ollama was not found. Install it from ollama.com, then run: ollama pull qwen2.5:7b
) else (
    ollama pull qwen2.5:7b
    if errorlevel 1 echo WARNING: Could not download qwen2.5:7b. Make sure Ollama is running, then run: ollama pull qwen2.5:7b
)

echo.
echo [3/4] Building the branch and ATM database...
venv\Scripts\python scripts\build_locations.py
if errorlevel 1 goto :fail_locations

echo.
echo [4/4] Building the knowledge base...
venv\Scripts\python scripts\build_knowledge_base.py
if errorlevel 1 goto :fail_kb

echo.
echo Setup finished. Double-click run.bat to open the chatbot.
pause
exit /b 0

:no_python
echo.
echo SETUP FAILED: Python was not found. Install Python 3.12 and tick "Add Python to PATH".
goto :end_fail

:fail_venv
echo.
echo SETUP FAILED: Could not create the venv folder. Delete it if it exists and run setup.bat again.
goto :end_fail

:fail_pip
echo.
echo SETUP FAILED: Package install did not finish. Check your internet connection and the error above.
goto :end_fail

:fail_locations
echo.
echo SETUP FAILED: Building the branch and ATM database failed. See the error above.
goto :end_fail

:fail_kb
echo.
echo SETUP FAILED: Building the knowledge base failed. See the error above.
echo If the error mentions "tokenizers", run setup.bat again so the pinned versions are installed.
goto :end_fail

:end_fail
echo Setup did NOT finish. The chatbot will not work until this is fixed.
pause
exit /b 1
