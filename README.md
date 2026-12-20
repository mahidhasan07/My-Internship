# SARA: Sonali Automated Response Assistant (Sonali Bank AI chatbot, RAG)

![SARA](Asset/images/sara_logo.png)

An information chatbot for Sonali Bank PLC that answers questions about **deposits, loans, banking services,
Sonali e-Wallet, Sonali eSheba and agent banking** from the bank's own published documents, shows
**step-by-step guides** (open an account, change a mobile number, block a card...), gives **official PDF
forms to download**, shows **app pictures**, and finds **branches and ATMs** from the official list.
It understands **English and Bangla**, fixes small spelling mistakes, and offers **"Did you mean ...?"**
buttons when a question is unclear. Chats are kept in a sidebar like ChatGPT/Claude (New chat, recent chats).

**New: wake word, soft voice, bank-only internet answers.** Say "SARA", "Hey SARA" or "Hi Sara" and she answers
("Yes, I'm here"); "Hey SARA, what is…" asks straight away. After about a minute of silence the voice chat sleeps
and wakes only on her name. SARA speaks with a soft female Indian/South Asian voice when the browser has one
(Edge: Neerja for English, Tanishaa/Nabanita for Bangla; Chrome: Google English (India)), and listens with Indian
English recognition. The internet is searched only for Sonali Bank and banking questions ("Sonali Bank …"),
and a result is shown only if it is about Sonali Bank and the question; general questions get a polite
"outside what I know".

**New: talk over SARA (barge-in).** In voice chat SARA keeps listening while she speaks. As soon as you start
talking she stops at once, listens, and answers (her own voice coming back through the speakers is ignored). A
greeting or name in a location question ("hey Sara, I live in Uttara, Dhaka…") no longer hides the area.

**New in round 6:**
- **Quick internet answers** (now limited to Sonali Bank questions, see above): when SARA has no information, it searches the internet and replies in one or two sentences, marked "🌐 From the internet" and
  "not from Sonali Bank". Questions about Sonali Bank or your own account are never sent to the internet, and
  nor is anything with account numbers, phone numbers, e-mails or PIN/OTP words. Google's search API
  (Custom Search JSON API) no longer accepts new customers and closes on 1 Jan 2027, so SARA uses DuckDuckGo
  Instant Answers and Wikipedia (no key needed); set `BRAVE_API_KEY` to add the Brave Search API, or
  `INTERNET_SEARCH=off` to switch it off (`Model/internet_search.py`).
- **Faster voice chat:** no more "one moment, I'm checking". A spoken question gets an instant answer (guide,
  memory, the matching sentences of the documents, or the internet; the slow language model is skipped) and SARA
  says only one or two short sentences; the full answer is in the chat.
- **About SARA:** "Who built you?" → "I was built by Software Engineer Mahid Hasan." Questions about how SARA was
  built (language, model, code, database, servers) get "this is confidential".
- **Cards:** a new overview answers "debit card fee", "difference between debit and credit card", "TakaPay card"
  and "what cards does Sonali Bank have".
- **Stronger protection** in four layers (`Controller/guard.py`, see [docs/SECURITY.md](docs/SECURITY.md)): attack
  detection (prompt injection, role play, code, shell, SQL and template tricks, English and Bangla), files and web
  text treated as data only, an output check that hides secrets and internal details, and a 2-minute pause after
  3 attacks in 10 minutes.

**New: card services.** 12 more official Card Division forms (e-commerce, US dollar endorsement, payment slip,
limit increase, dispute, letter of authority, CIB undertaking, D.P. note F-61, F-63, revival letter F-108,
supplementary documents) and instant answers from the 2020 Sonali Credit Card Guideline (Circular 232): who can
apply and documents, limits and card types, fees and interest, cash limits, paying the bill, using the card
abroad, online payments, failed ATM transactions and Card Division contacts.

**New in round 4 (SARA):**
- **Branding:** SARA logo and avatar; login with your name and how to be addressed (Sir / Madam / name);
  greeting by time of day ("Good Evening, Mahid Hasan Sir") and "Hi Mahid, this is SARA…"; 👨‍💼/👩‍💼 avatars.
- **Faster and more accurate:** the language model is only used when the documents clearly match (otherwise
  SARA answers at once from a guide, its memory or the official website, or asks "Did you mean"); 60-second
  limit, the model is kept loaded, real English words are never "corrected" (password ≠ passport), and
  "Sonali Bank" in a question no longer pulls in unrelated answers.
- **Shared learning memory** (`Model/learned_memory.py`): good answers are remembered for all later users, and
  when a user clicks a "Did you mean" button SARA learns what the unclear question meant.
- **Voice typing (mic button):** keeps listening and writes your words live into the message box; you can still type and
  edit while it listens. Tap the mic again to stop.
- **Voice chat (wave button):** opens a pop-up with a talking gold taka coin. Speak, and SARA answers in text in the
  pop-up and out loud, then listens again. Tap the coin to interrupt. Voice commands: "new chat", "switch to Bangla" /
  "English", "repeat", "scroll up/down", "my files", "minimum balance page", "call the helpline", "log out", "stop".
- **If voice does nothing:** use Chrome or Edge, open SARA at `http://localhost:8501`, and allow the microphone
  (lock icon in the address bar). Chrome and Edge need internet for speech recognition. SARA now says which of these is wrong.
- **Files:** attach PDF, Word, text or photos with "+"; SARA answers from the file. Files stay in **My files**
  until logout (never saved on disk); type and content checks protect against harmful files.
- **"Please wait" messages** while searching; warnings and sources are behind a **!** button.
- **Idle logout:** "Are you there?" after 8 minutes, logout after 10 minutes, and everything is cleared.
- **Fun:** a draggable SARA pet that springs back, and a money plant that grows taka notes and blows them away.
- **Every screen:** phone, tablet, laptop and very small screens (watches) are supported.

**New in round 3:**
- **About the bank:** vision, mission, chairman, managing director, profile and helpline, from the official pages.
- **Urgent help:** "someone took money from my account" or "my account was hacked" gets the call centre
  (16639), 999, the nearest police station (map), the branch contacts and the Bangladesh Bank hotline (16236).
- **Nearest branch from a sentence:** "I live in Uttara, which branch is closest?"
- **"I'm stuck at this step, what next?"** shows the current and next step of the guide being followed.
- **Always an answer:** Banglish and typos are fixed, the closest guide is shown as a best guess, small talk
  gets a friendly reply, and when the documents have nothing the official website is checked live.
- **Fast:** repeated questions come from an answer cache (memory).
- **UI:** English/বাংলা switch, Save buttons (answer or whole chat), call buttons for phone numbers, a
  branch/ATM finder that lists results while you type (D, Dh, ...), and a **Minimum balance** page.
- **Security:** see [docs/SECURITY.md](docs/SECURITY.md).
Built by **Md. Mahid Hasan Remon** (Member 5, RAG backend) during the internship at the Information Technology
Division (Business IT), Sonali Bank PLC, CSC 4299, AIUB.

> Internship prototype. It is not an official Sonali Bank service, cannot access accounts, cannot make
> transactions or approve loans, and never asks for a PIN, password or OTP.

**Stack:** Python · Streamlit · Ollama · Qwen2.5:7B (or any OpenAI-compatible API online) · ChromaDB + BM25 · PyPDF · SQLite

## Folders (Model / View / Controller)

| Folder | What is inside | Phase |
|---|---|---|
| `Model/source_register.py` | Source register (official links only) and downloader | 2 |
| `Model/document_processor.py` | HTML/PDF text extraction, cleaning, chunking with source metadata | 3 |
| `Model/vector_store.py` | Embeddings and ChromaDB index; `search_chunks()` | 4 |
| `Model/keyword_search.py`, `Model/retriever.py` | BM25 keyword search, spelling correction, hybrid ranking | 4 |
| `Model/guides.py`, `data/knowledge/` | 48 step-by-step guides, 17 forms, minimum balances, curated e-Wallet/eSheba/agent banking documents | 2, 6 |
| `Model/llm.py` | Ollama (PC) or OpenAI-compatible API (online), or none; clear errors; health check | 5 |
| `Model/bootstrap.py` | Builds the database and the index on first start | 10 |
| `Controller/chatbot_controller.py` | **RAG backend: `answer_question()`** | **6** |
| `Controller/safety.py`, `router.py`, `prompt_builder.py` | Answer rules, routing, system prompt | **6** |
| `Controller/guide_matcher.py` | Matches how-to questions to guides; "Did you mean ...?" suggestions | **6** |
| `Controller/intents.py` | Urgent fraud help, small talk, "I'm stuck, what next?", off-topic replies | **6** |
| `Model/answer_cache.py`, `Model/web_lookup.py` | Answer cache; live lookup on www.sonalibank.com.bd only | **6** |
| `View/branch_finder.py`, `View/formatting.py` | Type-ahead branch/ATM finder; call buttons, minimum balance cards | 7 |
| `View/client_extras.py` | Voice typing/chat, idle logout, pet and money plant (browser side) | 7 |
| `Model/learned_memory.py`, `Model/uploads.py`, `Controller/file_answers.py` | Shared learning memory; safe file reading; answers from files | 6 |
| `View/chat_view.py`, `View/chat_state.py`, `app.py` | Streamlit chat with New chat and recent chats, forms, pictures | 7 |
| `Asset/css/style.css`, `Asset/forms/`, `Asset/images/` | Theme; official PDF forms; app screenshots and lists | 7 |
| `Model/location_db.py` | Branch/ATM SQLite database and free-text search | 8 |
| `tests/`, `scripts/evaluate.py` | 260 automated tests and the 26-question evaluation | 9 |
| `data/` | Source register, downloaded official documents, chunks, branch/ATM CSVs | 2, 3, 8 |
| `docs/` | Backend contract and evaluation results | 6, 9, 10 |
| `legacy-php-site/` | The earlier PHP website with an intent-classifier chatbot | – |

How Phase 6 works, step by step: [docs/phase6_backend.md](docs/phase6_backend.md).

## Run it on Windows

1. Install **Python 3.12** from python.org (tick "Add Python to PATH").
2. Install **Ollama** from ollama.com/download and leave it running.
3. Double-click **`setup.bat`** (once). It installs the packages, downloads Qwen2.5:7B (about 4.7 GB),
   and builds the branch/ATM database and the ChromaDB knowledge base.
4. Double-click **`run.bat`**. The chatbot opens at <http://localhost:8501>.

If `setup.bat` ends with **SETUP FAILED**, read the line above it, fix that, and run `setup.bat` again.
An error about `tokenizers` / `enable_truncation` means an old install picked up tokenizers 1.0;
running `setup.bat` again installs the pinned version (below 1.0).

A PC with less than 16 GB of RAM can use the smaller model: `ollama pull qwen2.5:3b`, then
`set LLM_MODEL=qwen2.5:3b` before `run.bat`. All settings are in `config.py`.

Manual commands:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5:7b
python scripts\build_locations.py
python scripts\build_knowledge_base.py
streamlit run app.py
```

## Data

- **Documents:** 15 official pages and PDFs from sonalibank.com.bd, listed in `data/source_register.csv`
  (deposits 3, loans 5, services 7). `scripts/collect_sources.py` downloads them again.
- **Curated documents:** `data/knowledge/*.md` (e-Wallet, eSheba, agent banking, customer service form,
  locker branches, account opening and forms), written from official pages, the e-Wallet and eSheba user
  manuals and the official forms, each registered with its official link (KB-01 to KB-06).
- **Guides and forms:** `data/knowledge/guides.json` (41 tasks, English and Bangla) and `forms.json`
  (17 official PDFs in `Asset/forms/`, each with its sonalibank.com.bd link).
- **Processing:** 127 chunks (`data/processed/chunks.json`); what happened to each document is in
  `data/processed/ingestion_report.json`. Two PDFs (interest rates, schedule of charges) are scanned or use an
  old Bangla font, so they have no readable text and are not indexed; they would need OCR.
- **Locations:** 1,231 branches and 237 ATMs from the official lists (`data/locations/`, see SOURCE.md).
- **Embeddings:** ChromaDB's default all-MiniLM-L6-v2 (English). For better Bangla retrieval set
  `EMBEDDING_MODEL=ollama:bge-m3` after `ollama pull bge-m3`, then rebuild the knowledge base.

## Tests

```
python -m pytest -q tests          # 260 tests; the language model is replaced by fakes
python scripts\evaluate.py         # 26 real questions end to end with Qwen2.5 (Ollama must run)
```

Results are written to `docs/evaluation_results.md` and `.csv`. Latest run with Qwen2.5:7B: 19 of 21 passed (failed cases explained there).

## Known limitations

- Answers are only as current as the downloaded documents; rates and charges must be confirmed at a branch.
- The 7B model can still misread a passage. Every answer shows its sources so it can be checked, and
  figures that do not appear in the sources are flagged. See the evaluation results for failed cases.
- Bangla questions work best for topics with Bangla guides and documents (apps, agent banking, account
  services); the default embedding model is English, so Bangla relies on keyword search.
- It is not connected to any bank system.

## Put it online (Streamlit Community Cloud, free)

See [docs/deploy_online.md](docs/deploy_online.md). Online there is no Ollama, so either add a free API key
(for example Groq) in the app's Secrets, or leave it out: guides, forms, pictures, branch/ATM search and the
matching document text still work.
