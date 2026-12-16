"""Sonali Bank AI chatbot (RAG). Start with:  streamlit run app.py

On Streamlit Community Cloud, settings such as LLM_API_KEY come from the app's Secrets; they are
copied into environment variables before config.py is read.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import streamlit as st

    for _key, _value in st.secrets.items():
        if isinstance(_value, (str, int, float, bool)):
            os.environ.setdefault(_key, str(_value))
except Exception:  # no secrets file (normal when running on a PC)
    pass

from View.chat_view import main  # noqa: E402

main()
