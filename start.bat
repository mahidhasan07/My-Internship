@echo off
REM Starts the Python AI chatbot and the PHP website, then opens the browser.
REM Needs Python 3.10+ and PHP 8.1+ (for example from XAMPP).
cd /d "%~dp0"

set PHP=php
where php >nul 2>nul || (if exist "C:\xampp\php\php.exe" set PHP=C:\xampp\php\php.exe)
"%PHP%" -v >nul 2>nul || (echo PHP was not found. Install XAMPP or PHP 8 and try again. & pause & exit /b 1)
where python >nul 2>nul || (echo Python was not found. Install Python 3.10+ from python.org and tick "Add to PATH". & pause & exit /b 1)

if not exist venv (
    echo Setting up Python packages for the first time...
    python -m venv venv
    call venv\Scripts\python -m pip install -r Model\chatbot\requirements.txt
)

start "Sonali Bank AI chatbot (Python)" cmd /k "cd Model\chatbot && ..\..\venv\Scripts\python -m uvicorn main:app --port 8000"
start "Sonali Bank website (PHP)" cmd /k ""%PHP%" -S 127.0.0.1:8080 index.php"
timeout /t 4 >nul
start http://127.0.0.1:8080
echo Website: http://127.0.0.1:8080   Staff login: admin / sonali123
echo Close the two server windows to stop.
