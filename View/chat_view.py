"""Phase 7: Streamlit chat interface. It only displays; all logic is in Controller.answer_question.

Sidebar: New chat, recent chats (like ChatGPT/Claude), example questions and system status.
Answers can show numbered steps, downloadable official PDF forms, pictures, links, sources and
"Did you mean ...?" buttons.
"""
import html

import streamlit as st

import config
from Controller import answer_question
from View import chat_state

EXAMPLES = {
    "📱 Apps: e-Wallet & eSheba": ["How do I open an account online?", "What is Sonali e-Wallet?", "How do I send money with e-Wallet?",
                                   "I forgot my e-wallet PIN"],
    "🧾 Forms & account services": ["How do I change my mobile number?", "I lost my cheque book", "How do I block my debit card?",
                                    "Give me the forms"],
    "💰 Deposits": ["What is the minimum deposit for a savings account?", "How does the DPS / RD scheme work?",
                   "Tell me about the Hajj savings scheme"],
    "🏦 Loans": ["What documents do I need for a personal loan?", "Who can get a Digital Nano Loan?",
                "What is the CMSME loan for women entrepreneurs?"],
    "🛎️ Services": ["How do I register for SMS banking?", "What is the credit card cash withdrawal limit?",
                   "When are branches open?", "Which branches have lockers?", "What is agent banking?"],
    "📍 Branch & ATM": ["ATM in Sylhet", "Branch in Bogura", "Gulshan branch"],
    "🇧🇩 বাংলায়": ["ই-সেবা দিয়ে একাউন্ট খুলব কিভাবে", "এজেন্ট ব্যাংকিং কি", "মোবাইল নম্বর পরিবর্তন করব কিভাবে"],
}
QUICK_START = [("📱", "Open an account online", "How do I open an account online?"),
               ("💸", "Send money with e-Wallet", "How do I send money with e-Wallet?"),
               ("📄", "Download bank forms", "Give me the forms"),
               ("☎️", "Change my mobile number", "How do I change my mobile number?"),
               ("🏦", "Personal loan documents", "What documents do I need for a personal loan?"),
               ("📍", "Find an ATM", "ATM in Sylhet")]
STATUS_LABEL = {"answered": "Answer", "passages": "From documents (AI writing off)", "location": "Location search",
                "no_information": "Not in documents", "refused": "Safety rule", "clarify": "Needs detail",
                "invalid_input": "Input check", "error": "Error"}
ROUTE_LABEL = {"guide": "Step-by-step guide", "documents": "From bank documents", "location": "Branch/ATM list"}


# ------------------------------------------------------------------------------ setup
@st.cache_resource(show_spinner="Preparing the knowledge base (first start only)...")
def _prepare():
    from Model.bootstrap import ensure_ready
    try:
        return ensure_ready(log=lambda *_: None)
    except Exception as error:  # shown in the status panel; answers still explain the problem
        return {"error": str(error)}


@st.cache_data(show_spinner=False)
def _file_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def _load_css():
    css = (config.ROOT / "Asset" / "css" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _ask(question):
    st.session_state["pending_question"] = question


# ------------------------------------------------------------------------------ sidebar
def _sidebar():
    with st.sidebar:
        st.markdown("<div class='sb-side-brand'><span class='sb-logo sm'>SB</span> Sonali Bank Assistant</div>",
                    unsafe_allow_html=True)
        if st.button("➕  New chat", type="primary", width="stretch", key="new_chat"):
            chat_state.new_chat(st.session_state)
            st.rerun()

        chats = chat_state.list_chats(st.session_state)
        if chats:
            st.markdown("<div class='sb-side-label'>Recent chats</div>", unsafe_allow_html=True)
            for chat_id, chat in chats[:15]:
                is_current = chat_id == st.session_state["current_chat"]
                cols = st.columns([0.84, 0.16])
                if cols[0].button(("💬 " if is_current else "") + chat["title"], key=f"open_{chat_id}", width="stretch",
                                  type="secondary" if is_current else "tertiary"):
                    chat_state.switch(st.session_state, chat_id)
                    st.rerun()
                if cols[1].button("🗑", key=f"del_{chat_id}", help="Delete this chat", type="tertiary"):
                    chat_state.delete(st.session_state, chat_id)
                    st.rerun()

        st.markdown("<div class='sb-side-label'>Try a question</div>", unsafe_allow_html=True)
        for topic, questions in EXAMPLES.items():
            with st.expander(topic):
                for q in questions:
                    st.button(q, key=f"ex_{q}", on_click=_ask, args=(q,), type="tertiary")
        with st.expander("⚙️ System status"):
            _health()
        st.caption("Chats stay in this browser tab only. Never type your PIN, OTP or card number.")


def _health():
    from Model.bootstrap import knowledge_base_ready
    from Model.llm import status

    llm = status()
    if llm["provider"] == "none":
        st.markdown("<span class='sb-status-warn'>● AI writing off: answers show guides and document text</span>",
                    unsafe_allow_html=True)
    elif llm["provider"] == "api":
        st.markdown(f"<span class='sb-status-ok'>● Online AI model: {html.escape(llm['model'])}</span>", unsafe_allow_html=True)
    elif not llm["running"]:
        st.markdown("<span class='sb-status-warn'>● Ollama is not running: guides and document text only</span>",
                    unsafe_allow_html=True)
    elif not llm["model_ready"]:
        st.markdown(f"<span class='sb-status-bad'>● Model missing: run <code>ollama pull {llm['model']}</code></span>",
                    unsafe_allow_html=True)
    else:
        st.markdown(f"<span class='sb-status-ok'>● {llm['model']} ready (on this PC)</span>", unsafe_allow_html=True)
    kb = knowledge_base_ready()
    st.markdown(f"<span class='{'sb-status-ok' if kb else 'sb-status-bad'}'>● Knowledge base "
                f"{'ready' if kb else 'not built'}</span>", unsafe_allow_html=True)
    db = config.LOCATIONS_DB.exists()
    st.markdown(f"<span class='{'sb-status-ok' if db else 'sb-status-bad'}'>● Branch/ATM database "
                f"{'ready' if db else 'not built'}</span>", unsafe_allow_html=True)


# ------------------------------------------------------------------------------ messages
def _header():
    st.markdown("<div class='sb-title'><div class='sb-logo'>SB</div><div><h1>Sonali Bank AI Assistant</h1>"
                "<p class='sb-sub'>Accounts • e-Wallet & eSheba • Forms • Deposits • Loans • Branch &amp; ATM finder"
                " • English & বাংলা</p></div></div>", unsafe_allow_html=True)


def _welcome():
    st.markdown("<div class='sb-welcome'><h3>How can I help you today?</h3><p>Ask in English or Bangla. I can show "
                "step-by-step guides, give you official forms to download, explain products from the bank's "
                "documents, and find branches and ATMs.</p></div>", unsafe_allow_html=True)
    cols = st.columns(3)
    for i, (icon, label, question) in enumerate(QUICK_START):
        cols[i % 3].button(f"{icon}  {label}", key=f"qs_{i}", on_click=_ask, args=(question,), width="stretch")
    st.markdown("<div class='sb-notice'><b>Prototype notice:</b> answers come from Sonali Bank PLC's published "
                "documents, forms and official branch/ATM list. It cannot see accounts or approve loans. "
                "Never share your PIN, password or OTP.</div>", unsafe_allow_html=True)


def _image(target, image):
    try:
        target.image(image["file"], caption=image.get("caption"), width="stretch")
    except Exception:  # a missing picture must not break the answer
        pass


def _render_reply(reply, key):
    if reply.get("corrected"):
        st.caption(f"🔎 Showing results for: *{reply['corrected']}*")
    st.markdown(reply["answer"])

    images = reply.get("images") or []
    phones = [i for i in images if not i.get("wide")]
    pages = [i for i in images if i.get("wide")]
    if phones:
        cols = st.columns(3)
        for i, image in enumerate(phones[:3]):
            _image(cols[i], image)
    if pages:
        with st.expander(f"🖼️ Show the picture{'s' if len(pages) > 1 else ''} ({len(pages)})", expanded=not phones):
            for image in pages:
                _image(st, image)

    for i, form in enumerate(reply.get("forms") or []):
        cols = st.columns([0.62, 0.38])
        cols[0].markdown(f"<div class='sb-form'>📄 <b>{html.escape(form['title'])}</b><br><span>{html.escape(form.get('title_bn', ''))}"
                         f"</span></div>", unsafe_allow_html=True)
        try:
            cols[1].download_button("⬇️ Download PDF", data=_file_bytes(form["path"]), file_name=form["file"],
                                    mime="application/pdf", key=f"dl_{key}_{i}", width="stretch")
        except OSError:
            pass
        if form.get("url"):
            cols[1].markdown(f"<a class='sb-small-link' href='{html.escape(form['url'])}' target='_blank'>Official link ↗</a>",
                             unsafe_allow_html=True)

    if reply.get("links"):
        st.markdown(" · ".join(f"🔗 [{l['label']}]({l['url']})" for l in reply["links"]))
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
        st.markdown("<div class='sb-source'>📚 <b>Sources:</b> " + " · ".join(items) + "</div>", unsafe_allow_html=True)

    suggestions = reply.get("suggestions") or []
    if suggestions:
        label = "Did you mean:" if reply.get("status") in ("no_information", "clarify") else "Related:"
        st.markdown(f"<div class='sb-side-label'>{label}</div>", unsafe_allow_html=True)
        cols = st.columns(min(len(suggestions), 2))
        for i, s in enumerate(suggestions):
            cols[i % len(cols)].button(f"↪ {s}", key=f"sg_{key}_{i}", on_click=_ask, args=(s,), width="stretch")

    status = STATUS_LABEL.get(reply.get("status"), "")
    if reply.get("status") == "answered":
        status = ROUTE_LABEL.get(reply.get("route"), status)
    st.markdown(f"<div class='sb-meta'>{status} · {reply.get('latency_ms', 0) / 1000:.1f} s</div>", unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="Sonali Bank AI Assistant", page_icon="🏦", layout="centered",
                       initial_sidebar_state="expanded")
    _load_css()
    _prepare()
    chat_state.ensure(st.session_state)
    _sidebar()
    _header()

    chat = chat_state.current(st.session_state)
    chat_id = st.session_state["current_chat"]
    if not chat["messages"]:
        _welcome()
    for n, m in enumerate(chat["messages"]):
        with st.chat_message(m["role"], avatar="🏦" if m["role"] == "assistant" else "🙂"):
            if m.get("reply"):
                _render_reply(m["reply"], f"{chat_id}_{n}")
            else:
                st.markdown(m["content"])

    typed = st.chat_input("Ask about accounts, e-Wallet, forms, loans, or a branch/ATM... (English বা বাংলা)")
    question = typed or st.session_state.pop("pending_question", None)
    if not question:
        return
    history = chat_state.history(st.session_state, config.HISTORY_TURNS)
    chat_state.add_message(st.session_state, "user", question)
    with st.chat_message("user", avatar="🙂"):
        st.markdown(question)
    with st.chat_message("assistant", avatar="🏦"):
        with st.spinner("Thinking..."):
            try:
                reply = answer_question(question, history)
            except Exception as error:  # the UI must never crash
                reply = {"status": "error", "answer": "Something went wrong. Please try again.", "notice": str(error)}
        _render_reply(reply, f"{chat_id}_{len(chat['messages'])}")
    chat_state.add_message(st.session_state, "assistant", reply["answer"], reply)
    st.rerun()
