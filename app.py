"""Sonali Bank AI chatbot (RAG). Start with:  streamlit run app.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from View.chat_view import main  # noqa: E402

main()
