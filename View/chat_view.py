"""Phase 7: Streamlit chat interface. It only displays; all logic is in Controller.answer_question."""
import html

import streamlit as st

import config
from Controller import answer_question

EXAMPLES = {
    "Deposits": ["What is the minimum deposit for a savings account?", "How does the DPS / RD scheme work?",
                 "Tell me about the Hajj savings scheme"],
    "Loans": ["What documents do I need for a personal loan?", "Who can get a Digital Nano Loan?",
              "What is the CMSME loan for women entrepreneurs?"],
    "Services": ["How do I register for SMS banking?", "What is the credit card cash withdrawal limit?",
                 "When are branches open?"],
    "Branch & ATM": ["ATM in Sylhet", "Branch in Bogura", "Gulshan branch"],
}
STATUS_LABEL = {"answered": "Answer from documents", "location": "Location search", "no_information": "Not in documents",
                "refused": "Safety rule", "clarify": "Needs detail", "invalid_input": "Input check", "error": "Error"}


def _load_css():
    css = (config.ROOT / "Asset" / "css" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _header():
    st.markdown("<div class='sb-title'><div class='sb-logo'>SB</div><h1>Sonali Bank AI Assistant</h1></div>"
                "<p class='sb-sub'>Deposits • Loans • Services • Branch &amp; ATM finder</p>"
                "<div class='sb-notice'><b>Prototype notice:</b> answers come from Sonali Bank PLC's published "
                "documents and official branch/ATM list. It cannot access accounts or approve loans. "
                "Never share your PIN, password or OTP.</div>", unsafe_allow_html=True)


def _sidebar():
    with st.sidebar:
        st.subheader("Try a question")
        clicked = None
        for topic, questions in EXAMPLES.items():
            st.caption(topic)
            for q in questions:
                if st.button(q, key=f"ex_{q}"):
                    clicked = q
        st.divider()
        if st.button("🗑️ Clear chat"):
            st.session_state.messages = []
            st.rerun()
        _health()
        return clicked


def _health():
    from Model.llm import status

    st.caption("System status")
    llm = status()
    if not llm["running"]:
        st.markdown("<span class='sb-status-bad'>● Ollama is not running</span>", unsafe_allow_html=True)
    elif not llm["model_ready"]:
        st.markdown(f"<span class='sb-status-bad'>● Model missing: run <code>ollama pull {llm['model']}</code></span>",
                    unsafe_allow_html=True)
    else:
        st.markdown(f"<span class='sb-status-ok'>● {llm['model']} ready</span>", unsafe_allow_html=True)
    kb = config.CHROMA_DIR.exists() and any(config.CHROMA_DIR.iterdir())
    st.markdown(f"<span class='{'sb-status-ok' if kb else 'sb-status-bad'}'>● Knowledge base "
                f"{'ready' if kb else 'not built'}</span>", unsafe_allow_html=True)
    db = config.LOCATIONS_DB.exists()
    st.markdown(f"<span class='{'sb-status-ok' if db else 'sb-status-bad'}'>● Branch/ATM database "
                f"{'ready' if db else 'not built'}</span>", unsafe_allow_html=True)


def _render_extras(reply):
    if reply.get("notice") and reply.get("status") != "error":
        st.markdown(f"<div class='sb-caution'>⚠️ {html.escape(reply['notice'])}</div>", unsafe_allow_html=True)
    if reply.get("status") == "error" and reply.get("notice"):
        st.caption(f"Technical detail: {reply['notice']}")
    if reply.get("sources"):
        items = []
        for s in reply["sources"]:
            label = html.escape(s["title"] + (f" › {s['section']}" if s.get("section") else ""))
            if s.get("page") and str(s.get("url", "")).lower().endswith(".pdf"):
                label += f", page {s['page']}"
            url = html.escape(s.get("url") or "")
            items.append(f"<a href='{url}' target='_blank'>{label}</a>" if url else label)
        st.markdown("<div class='sb-source'>📄 <b>Sources:</b> " + " · ".join(items) + "</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='sb-meta'>{STATUS_LABEL.get(reply.get('status'), '')} · "
                f"{reply.get('latency_ms', 0) / 1000:.1f} s</div>", unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="Sonali Bank AI Assistant", page_icon="🏦", layout="centered")
    _load_css()
    _header()
    clicked = _sidebar()

    if "messages" not in st.session_state:
        st.session_state.messages = []
    for m in st.session_state.messages:
        with st.chat_message(m["role"], avatar="🏦" if m["role"] == "assistant" else "🙂"):
            st.markdown(m["content"])
            if m.get("reply"):
                _render_extras(m["reply"])

    question = st.chat_input("Ask about deposits, loans, services, or a branch/ATM...") or clicked
    if not question:
        return
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages][-2 * config.HISTORY_TURNS:]
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🙂"):
        st.markdown(question)
    with st.chat_message("assistant", avatar="🏦"):
        with st.spinner("Searching the bank's documents..."):
            try:
                reply = answer_question(question, history)
            except Exception as error:  # the UI must never crash
                reply = {"status": "error", "answer": "Something went wrong. Please try again.", "notice": str(error)}
        st.markdown(reply["answer"])
        _render_extras(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply["answer"], "reply": reply})
