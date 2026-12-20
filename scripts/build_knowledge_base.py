"""Phases 2-4 in one command: download sources (if missing), make chunks, build ChromaDB.

Run from the project folder:  python scripts/build_knowledge_base.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Model.document_processor import build_chunks  # noqa: E402
from Model.source_register import download_sources  # noqa: E402
from Model.vector_store import build_index  # noqa: E402

if __name__ == "__main__":
    print("1/3 Checking source documents ...")
    for source_id, status in download_sources().items():
        print(f"    {source_id:8} {status}")
    print("2/3 Extracting and chunking ...")
    chunks, report = build_chunks()
    for source_id, info in report.items():
        print(f"    {source_id:8} {info['status']:<20} chunks: {info.get('chunks', 0)}")
    print(f"    total chunks: {len(chunks)}")
    print("3/3 Building the ChromaDB index (first run downloads the embedding model) ...")
    print(f"    indexed {build_index(chunks)} chunks. Done.")
