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

# ----- Phase 5: language model (Ollama) --------------------------------------
OLLAMA_URL = _env("OLLAMA_URL", "http://localhost:11434")
LLM_MODEL = _env("LLM_MODEL", "qwen2.5:7b")       # use qwen2.5:3b on a PC with less than 16 GB RAM
LLM_TEMPERATURE = float(_env("LLM_TEMPERATURE", "0"))
LLM_TIMEOUT_SECONDS = int(_env("LLM_TIMEOUT_SECONDS", "300"))
LLM_MAX_TOKENS = int(_env("LLM_MAX_TOKENS", "400"))

# ----- Phase 6: answer rules ---------------------------------------------------------
MAX_QUESTION_CHARS = 500
MAX_CONTEXT_CHARS = 6000          # context passed to the model (keeps 7B models fast)
HISTORY_TURNS = 2                 # earlier turns used to understand follow-up questions

OFFICIAL_CONTACT = ("Please contact your nearest Sonali Bank branch or the official website "
                    "(www.sonalibank.com.bd) for confirmed information.")
