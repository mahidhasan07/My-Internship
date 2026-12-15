@echo off
REM Runs the Python chatbot tests and the PHP model tests.
cd /d "%~dp0"
set PHP=php
where php >nul 2>nul || (if exist "C:\xampp\php\php.exe" set PHP=C:\xampp\php\php.exe)
if not exist venv (python -m venv venv & call venv\Scripts\python -m pip install -r Model\chatbot\requirements.txt)
call venv\Scripts\python -m pytest -q Model\chatbot\tests
"%PHP%" tests\ModelTest.php
pause
