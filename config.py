"""All settings in one place. Every value can be overridden with an environment variable."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _env(name, default):
    return os.getenv(name, default)


# ----- Data files -------------------------------------------------------------
SOURCE_REGISTER = ROOT / "data" / "source_register.csv"
RAW_DIR = ROOT / "data" / "raw"
CHUNKS_FILE = ROOT / "data" / "processed" / "chunks.json"
INGEST_REPORT = ROOT / "data" / "processed" / "ingestion_report.json"
BRANCHES_CSV = ROOT / "data" / "locations" / "branches.csv"
ATMS_CSV = ROOT / "data" / "locations" / "atms.csv"
KNOWLEDGE_DIR = ROOT / "data" / "knowledge"           # curated documents (Markdown) and the guide catalogue
GUIDES_FILE = KNOWLEDGE_DIR / "guides.json"
FORMS_FILE = KNOWLEDGE_DIR / "forms.json"
FORMS_DIR = ROOT / "Asset" / "forms"                   # official PDF forms offered for download
IMAGES_DIR = ROOT / "Asset" / "images"                 # app screenshots and lists shown in answers

# ----- Generated stores (not in Git) -------------------------------------------
CHROMA_DIR = Path(_env("CHROMA_DIR", ROOT / "storage" / "chroma"))
COLLECTION_NAME = _env("COLLECTION_NAME", "sonali_bank_docs")
LOCATIONS_DB = Path(_env("LOCATIONS_DB", ROOT / "storage" / "locations.db"))

# ----- Phase 3: chunking ------------------------------------------------------------
CHUNK_SIZE_WORDS = int(_env("CHUNK_SIZE_WORDS", "160"))
CHUNK_OVERLAP_WORDS = int(_env("CHUNK_OVERLAP_WORDS", "40"))
MIN_CHUNK_WORDS = int(_env("MIN_CHUNK_WORDS", "12"))

# ----- Phase 4: retrieval ------------------------------------------------------------
# "default" = ChromaDB's built-in all-MiniLM-L6-v2 (ONNX, runs on CPU, no PyTorch).
EMBEDDING_MODEL = _env("EMBEDDING_MODEL", "default")
TOP_K = int(_env("TOP_K", "4"))
MIN_SCORE = float(_env("MIN_SCORE", "0.30"))      # cosine similarity, 0..1

# ----- Phase 5: language model ------------------------------------------------
# LLM_PROVIDER: "auto" (an API key if one is set, otherwise local Ollama), "ollama", "api" or "none".
# "none" (or no model reachable) still answers: guides, locations and the matching document passages.
LLM_PROVIDER = _env("LLM_PROVIDER", "auto")
# Any OpenAI-compatible chat API (Groq, OpenRouter, OpenAI, ...). Used for the online version.
LLM_API_BASE = _env("LLM_API_BASE", "https://api.groq.com/openai/v1")
LLM_API_KEY = _env("LLM_API_KEY", "")
LLM_API_MODEL = _env("LLM_API_MODEL", "openai/gpt-oss-120b")   # a Groq production model (Dec 2026)
OLLAMA_URL = _env("OLLAMA_URL", "http://localhost:11434")
LLM_MODEL = _env("LLM_MODEL", "qwen2.5:7b")       # use qwen2.5:3b on a PC with less than 16 GB RAM
LLM_TEMPERATURE = float(_env("LLM_TEMPERATURE", "0"))
LLM_TIMEOUT_SECONDS = int(_env("LLM_TIMEOUT_SECONDS", "60"))   # never keep a user waiting minutes
LLM_MAX_TOKENS = int(_env("LLM_MAX_TOKENS", "300"))

# ----- Phase 6: answer rules ---------------------------------------------------------
MAX_QUESTION_CHARS = 500
MAX_CONTEXT_CHARS = 4000          # context passed to the model (keeps 7B models fast)
HISTORY_TURNS = 2                 # earlier turns used to understand follow-up questions
GUIDE_MIN_SCORE = float(_env("GUIDE_MIN_SCORE", "0.60"))      # show a step-by-step guide directly
SUGGEST_MIN_SCORE = float(_env("SUGGEST_MIN_SCORE", "0.30"))  # offer it as "Did you mean ...?"

OFFICIAL_CONTACT = ("Please call the Sonali Bank call centre at 16639, visit your nearest branch, or see "
                    "www.sonalibank.com.bd for confirmed information.")

# ----- Speed: answer cache ----------------------------------------------------------
CACHE_TTL_SECONDS = int(_env("CACHE_TTL_SECONDS", str(6 * 3600)))   # repeated questions come from memory
CACHE_MAX_ITEMS = int(_env("CACHE_MAX_ITEMS", "500"))

# ----- Live lookup on the official website (only www.sonalibank.com.bd) -------------
WEB_LOOKUP = _env("WEB_LOOKUP", "on").lower() not in ("off", "0", "false", "no")
WEB_TIMEOUT_SECONDS = float(_env("WEB_TIMEOUT_SECONDS", "6"))
WEB_CACHE_SECONDS = int(_env("WEB_CACHE_SECONDS", str(24 * 3600)))

# ----- Security ---------------------------------------------------------------------
RATE_LIMIT_QUESTIONS = int(_env("RATE_LIMIT_QUESTIONS", "15"))      # per visitor ...
RATE_LIMIT_WINDOW_SECONDS = int(_env("RATE_LIMIT_WINDOW_SECONDS", "60"))  # ... in this many seconds
SAFE_LINK_HOSTS = ("sonalibank.com.bd", "www.sonalibank.com.bd", "www.google.com", "google.com",
                   "play.google.com", "apps.apple.com", "www.bb.org.bd")

# ----- Accuracy and speed ---------------------------------------------------------------
# The language model is only asked when the documents clearly match (hybrid rank score); otherwise
# SARA answers at once from a guide, the shared memory or the official website, or asks "Did you mean".
LLM_MIN_RANK = float(_env("LLM_MIN_RANK", "0.65"))
LEARNING = _env("LEARNING", "on").lower() not in ("off", "0", "false", "no")
LEARNED_DB = Path(_env("LEARNED_DB", ROOT / "storage" / "learned.db"))

# ----- Uploads (kept in the browser session only, never written to disk) ---------------------
UPLOAD_MAX_MB = int(_env("UPLOAD_MAX_MB", "10"))
UPLOAD_TYPES = ["pdf", "docx", "txt", "csv", "png", "jpg", "jpeg", "webp"]
IDLE_WARN_SECONDS = int(_env("IDLE_WARN_SECONDS", str(8 * 60)))
IDLE_LOGOUT_SECONDS = int(_env("IDLE_LOGOUT_SECONDS", str(10 * 60)))
