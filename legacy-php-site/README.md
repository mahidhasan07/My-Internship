# Sonali Bank AI Chatbot Website (Internship Prototype)

A banking help website with an AI chatbot, built by **Md. Mahid Hasan Remon** during the internship at the
Information Technology Division (Business IT), Sonali Bank PLC, for CSC 4299 at AIUB.

> Prototype with **sample data**. It is not an official Sonali Bank service, has no access to customer
> accounts and never asks for a PIN, password or OTP.

## What it does

| Page | What you can do |
| --- | --- |
| Home (`/`) | Overview of the four service areas and how the chatbot works |
| Chat (`/chat`) | Ask about deposits, loans, services, or branch and ATM locations |
| Branch & ATM (`/locator`) | Search the sample branch and ATM list by city, area or type |
| Dashboard (`/dashboard`) | Staff view: questions per topic and day, fallback rate, confidence, reply time, unanswered questions, AI service status |

## How it is built (MVC + Python AI service)

```
Browser ──> index.php (router) ──> Controller ──> Model ──> SQLite (chat logs, locations)
                                       │             └──> ChatbotClient ──HTTP──> Python FastAPI (Model/chatbot)
                                       └──> View (HTML pages)  +  Asset (CSS, JS)
```

| Folder | Contents |
| --- | --- |
| `Asset/css` | `base.css` (colours, buttons), `layout.css` (header, footer), one file per page: `home`, `chat`, `locator`, `dashboard`, `auth`, `errors` |
| `Asset/js` | `app.js` (menu, helpers), `chat.js`, `locator.js`, `dashboard.js` |
| `Controller` | `BaseController`, `HomeController`, `ChatController` (validation, CSRF, rate limit), `LocatorController`, `AuthController`, `DashboardController` |
| `Model` | `Database` (SQLite setup), `ChatLogModel` (masked chat history, statistics), `LocationModel` (branch/ATM search), `ChatbotClient` (calls the Python service) |
| `Model/chatbot` | **Python AI chatbot**: `chatbot.py` (TF-IDF + logistic regression intent classifier, confidence threshold 0.55, fallback), `db.py` (location lookup), `privacy.py` (PIN/OTP guard and masking), `main.py` (FastAPI `POST /chat`, `GET /health`), `data/intents.json`, `data/branches.csv`, `tests/` |
| `View` | `layouts/` (header, footer), `home`, `chat`, `locator`, `dashboard`, `auth`, `errors`, and `streamlit_app.py` (Streamlit version of the chat) |

The chatbot classifies each question into one of five intents (greeting, deposit, loan, service, location),
plus an `out_of_scope` class. Answers come only from `intents.json`; location questions are answered from the
branch list. Low-confidence or unrelated questions get a safe fallback, and messages containing a PIN or OTP
get a security warning instead.

## Run it on your PC (Windows)

1. Install **Python 3.10+** (tick "Add Python to PATH") and **PHP 8.1+** (for example XAMPP, which puts PHP in `C:\xampp\php`).
2. Double-click **`start.bat`**. The first run installs the Python packages, then two server windows open and the browser goes to <http://127.0.0.1:8080>.
3. Staff dashboard login: `admin` / `sonali123` (change in `config.php` or with the `ADMIN_USER` / `ADMIN_PASS` environment variables).

Other options:

- **`start_streamlit.bat`**: the Streamlit chat only (no PHP needed), at <http://localhost:8501>.
- **`run_tests.bat`**: runs all tests.
- Linux/macOS: `./start.sh`.

Manual start:

```
python -m venv venv
venv\Scripts\activate
pip install -r Model\chatbot\requirements.txt
cd Model\chatbot && uvicorn main:app --port 8000      (window 1)
php -S 127.0.0.1:8080 index.php                        (window 2, from the project folder)
```

## Tests

- Python: `python -m pytest -q Model/chatbot/tests` (intent accuracy on sample questions, location lookup, fallback, PIN/OTP guard, masking, input limits)
- PHP: `php tests/ModelTest.php` (CSV import, search, SQL injection, masking, statistics, offline service)
- GitHub Actions (`.github/workflows/tests.yml`) runs both, lints every PHP file, and starts both servers for an end-to-end check on every push.

## Security measures

CSRF token on chat and login, 500-character limit, 20 messages per minute per visitor, prepared SQL statements,
HTML escaping in every view, personal data (card, phone, email, PIN-like codes) masked before saving,
and session regeneration on login.

## Limitations

Sample answers and locations, English only, no conversation memory, single-PC deployment.
Next steps: official content from the bank, Bangla examples, more training data from the dashboard's
"unanswered questions" list, and a retrieval (RAG) version as used by the rest of the team.
