#!/usr/bin/env bash
# Starts the Python AI chatbot and the PHP website (Linux / macOS).
set -e
cd "$(dirname "$0")"
if [ ! -d venv ]; then
  python3 -m venv venv
  venv/bin/pip install -r Model/chatbot/requirements.txt
fi
(cd Model/chatbot && ../../venv/bin/uvicorn main:app --port 8000) &
php -S 127.0.0.1:8080 index.php &
echo "Website: http://127.0.0.1:8080   Staff login: admin / sonali123   (Ctrl+C to stop)"
wait
