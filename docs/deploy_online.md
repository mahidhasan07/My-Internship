# Put the chatbot online (Streamlit Community Cloud)

Streamlit Community Cloud hosts Streamlit apps from GitHub for free. The repository
`mahidhasan07/My-Internship` is public, so it can be deployed directly.

## Deploy (about 5 minutes, done once)

1. Go to <https://share.streamlit.io> and sign in with the GitHub account `mahidhasan07`.
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Fill in:
   - Repository: `mahidhasan07/My-Internship`
   - Branch: `claude/project-thread-g0czsj` (or `main` once the work is merged there)
   - Main file path: `app.py`
   - App URL: choose a name, for example `sonali-bank-assistant-mahid`
4. Open **Advanced settings**, choose **Python 3.12**, and (optional, see below) paste the secrets.
5. Click **Deploy**. The first start takes a few minutes: it installs the packages, builds the branch/ATM
   database and the knowledge base (the embedding model is downloaded once).

Every `git push` to that branch updates the website automatically.

## AI writing online (optional)

Ollama runs only on your PC, so online the app needs an API key for full written answers.
Without a key it still works: step-by-step guides, forms, pictures, "Did you mean" buttons and branch/ATM
search are the same, and document questions show the matching text from the bank's documents.

To turn on AI answers with a free Groq key:

1. Create a key at <https://console.groq.com/keys>.
2. In the app on share.streamlit.io: **⋮ → Settings → Secrets**, paste:

```toml
LLM_API_KEY = "your-key-here"
# optional:
# LLM_API_MODEL = "openai/gpt-oss-120b"
# LLM_API_BASE = "https://api.groq.com/openai/v1"
```

Any OpenAI-compatible service works (OpenRouter, OpenAI...): change `LLM_API_BASE` and `LLM_API_MODEL`.
Never put the key in the code or in GitHub.

## Privacy

Chats are kept only in the visitor's browser tab (nothing is saved on the server). Questions that are sent
to the API provider contain the question and the matching bank document text, never account data; the
safety rules block PINs, OTPs and card numbers before anything is sent.
