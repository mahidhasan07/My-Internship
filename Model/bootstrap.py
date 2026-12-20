"""Builds the generated stores on first start (needed on a fresh PC or on Streamlit Community Cloud).

storage/ is not in Git, so the branch/ATM database and the ChromaDB index are created here from the
committed data files (data/locations/*.csv and data/processed/chunks.json).
"""
import config


def knowledge_base_ready() -> bool:
    return config.CHROMA_DIR.exists() and any(config.CHROMA_DIR.iterdir())


def ensure_ready(log=print) -> dict:
    done = {}
    if not config.LOCATIONS_DB.exists():
        from Model.location_db import build_database

        log("Building the branch and ATM database ...")
        done["locations"] = build_database()
    if not knowledge_base_ready() or not _index_matches_chunks():
        from Model.document_processor import load_chunks
        from Model.vector_store import build_index

        log("Building the knowledge base (first run downloads the embedding model) ...")
        done["chunks_indexed"] = build_index(load_chunks())
    return done


def _index_matches_chunks() -> bool:
    """Rebuild when chunks.json has changed (e.g. after a git pull added new documents)."""
    try:
        from Model.document_processor import load_chunks
        from Model.vector_store import _client

        collection = _client().get_collection(config.COLLECTION_NAME)
        return collection.count() == len(load_chunks())
    except Exception:
        return False
