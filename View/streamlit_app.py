"""Streamlit version of the chat window (same Python model as the PHP site).

Run:  streamlit run View/streamlit_app.py
This mirrors the Streamlit style used by the rest of the internship team,
so the chatbot can be demonstrated without PHP if needed.
"""
import os
import sys

import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Model", "chatbot"))

import chatbot  # noqa: E402
import db  # noqa: E402

st.set_page_config(page_title="Sonali Bank Virtual Assistant", page_icon="🏦", layout="centered")


@st.cache_resource
def _prepare_locations():
    db.init_db()
    return True


_prepare_locations()

st.markdown(
    """
    <style>
      .stApp header {background: #0b6b3a;}
      .sb-title {color:#08502b; margin-bottom:0}
      .sb-note {background:#fff6dc; color:#6b5000; padding:.6rem .9rem; border-radius:8px; font-size:.88rem}
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown("<h1 class='sb-title'>🏦 Sonali Bank Virtual Assistant</h1>", unsafe_allow_html=True)
st.caption("Deposits • Loans • Services • Branch & ATM finder")
st.markdown(
    "<div class='sb-note'>Internship prototype with sample data. Not an official Sonali Bank service. "
    "Never share your PIN, password or OTP.</div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Quick questions")
    quick = None
    for q in ["What is DPS?", "Home loan information", "I lost my card", "ATM in Gulshan", "Branch in Bogura"]:
        if st.button(q, use_container_width=True):
            quick = q
    if st.button("Clear chat", type="secondary"):
        st.session_state.messages = []
    st.divider()
    st.caption(f"Model: TF-IDF + logistic regression · confidence threshold {chatbot.THRESHOLD}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("meta"):
            st.caption(m["meta"])

question = st.chat_input("Type your question...") or quick
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    result = chatbot.reply(question)
    meta = f"Topic: {result['intent']} · confidence {round(result['confidence'] * 100)}%"
    st.session_state.messages.append({"role": "assistant", "content": result["answer"], "meta": meta})
    with st.chat_message("assistant"):
        st.markdown(result["answer"])
        st.caption(meta)
