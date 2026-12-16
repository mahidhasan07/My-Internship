"""Phase 7: Streamlit chat interface. It only displays; all logic is in Controller.answer_question.

Header: English / বাংলা switch and the Chat / Minimum balance pages.
Sidebar: New chat, branch & ATM finder (results while typing), recent chats (like ChatGPT/Claude),
Save chat, example questions and system status.
Answers can show numbered steps, downloadable official PDF forms, pictures, links, call buttons,
sources, a Save button and "Did you mean ...?" buttons.
"""
import html
import time
from pathlib import Path

import streamlit as st

import config
from Controller import answer_question
from View import branch_finder, chat_state
from View.formatting import call_buttons_html, min_balance_cards_html, plain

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
EXAMPLES_BN = {
    "📱 অ্যাপ: ই-ওয়ালেট ও ই-সেবা": ["ই-সেবা দিয়ে একাউন্ট খুলব কিভাবে", "সোনালী ই-ওয়ালেট কি", "ই-ওয়ালেট পিন ভুলে গেছি"],
    "🧾 ফরম ও সেবা": ["মোবাইল নম্বর পরিবর্তন করব কিভাবে", "চেক বই হারিয়ে গেছে", "ডেবিট কার্ড বন্ধ করব কিভাবে"],
    "💰 আমানত": ["হিসাব খুলতে কত টাকা লাগে", "একাউন্ট খুলব কিভাবে"],
    "🏦 সোনালী ব্যাংক": ["সোনালী ব্যাংকের ভিশন ও মিশন কি", "সোনালী ব্যাংকের এমডি কে", "সোনালী ব্যাংকের হেল্পলাইন নম্বর কত"],
    "🤝 এজেন্ট ব্যাংকিং": ["এজেন্ট ব্যাংকিং কি"],
}
EXAMPLES["🏛️ About the bank"] = ["What is the mission and vision of Sonali Bank?", "Who is the MD of Sonali Bank?",
                                "Who is the chairman of Sonali Bank?", "What is the Sonali Bank helpline number?"]
EXAMPLES["🆘 Help & safety"] = ["Someone took money from my account", "I live in Uttara, which branch is closest?",
                               "I'm stuck at the OTP step, what next?"]
QUICK_START = [("📱", "Open an account online", "How do I open an account online?"),
               ("💸", "Send money with e-Wallet", "How do I send money with e-Wallet?"),
               ("📄", "Download bank forms", "Give me the forms"),
               ("☎️", "Change my mobile number", "How do I change my mobile number?"),
               ("🏦", "Personal loan documents", "What documents do I need for a personal loan?"),
               ("📍", "Nearest branch", "I live in Dhanmondi, which branch is closest?")]
QUICK_START_BN = [("📱", "অনলাইনে একাউন্ট খোলা", "ই-সেবা দিয়ে একাউন্ট খুলব কিভাবে"),
                  ("💰", "সর্বনিম্ন জমা", "হিসাব খুলতে কত টাকা লাগে"),
                  ("📄", "ফরম ডাউনলোড", "সব ফরম দিন"),
                  ("☎️", "মোবাইল নম্বর পরিবর্তন", "মোবাইল নম্বর পরিবর্তন করব কিভাবে"),
                  ("🏛️", "ভিশন ও মিশন", "সোনালী ব্যাংকের ভিশন ও মিশন কি"),
                  ("📞", "হেল্পলাইন", "সোনালী ব্যাংকের হেল্পলাইন নম্বর কত")]
TEXT = {
    "en": {"new": "➕  New chat", "recent": "Recent chats", "try": "Try a question", "finder": "📍 Branch & ATM finder",
           "status": "⚙️ System status", "save_chat": "💾 Save this chat", "save": "💾 Save", "call": "Call",
           "privacy": "Chats stay in this browser tab only. Never type your PIN, OTP or card number.",
           "input": "Ask about accounts, e-Wallet, forms, loans, or a branch/ATM... (English বা বাংলা)",
           "welcome": "How can I help you today?", "thinking": "Thinking...",
           "welcome_p": "Ask in English or Bangla, even with spelling mistakes. I can show step-by-step guides, give you "
                        "official forms, explain products, and find the nearest branch or ATM.",
           "notice": "<b>Prototype notice:</b> answers come from Sonali Bank PLC's published documents, forms and the "
                     "official branch/ATM list. It cannot see accounts or approve loans. Never share your PIN, password or OTP.",
           "chat_tab": "💬 Chat", "mb_tab": "💰 Minimum balance", "mb_title": "Minimum balance to open an account",
           "mb_sub": "The first deposit you need for each Sonali Bank account, from the official deposit products page.",
           "shown_for": "Showing results for", "did_you_mean": "Did you mean:", "related": "Related:",
           "cached": "⚡ instant (from memory)", "sources": "Sources", "slow": "You are asking very fast. Please wait a "
           "few seconds and try again.", "download": "⬇️ Download PDF", "official": "Official link ↗",
           "pictures": "🖼️ Show the pictures"},
    "bn": {"new": "➕  নতুন চ্যাট", "recent": "সাম্প্রতিক চ্যাট", "try": "প্রশ্নের উদাহরণ", "finder": "📍 শাখা ও এটিএম খুঁজুন",
           "status": "⚙️ সিস্টেম অবস্থা", "save_chat": "💾 চ্যাট সংরক্ষণ", "save": "💾 সংরক্ষণ", "call": "কল",
           "privacy": "চ্যাট শুধু এই ব্রাউজার ট্যাবে থাকে। পিন, ওটিপি বা কার্ড নম্বর লিখবেন না।",
           "input": "একাউন্ট, ই-ওয়ালেট, ফরম, ঋণ বা শাখা/এটিএম সম্পর্কে জিজ্ঞেস করুন...",
           "welcome": "আজ আপনাকে কীভাবে সাহায্য করতে পারি?", "thinking": "উত্তর খুঁজছি...",
           "welcome_p": "বাংলা বা ইংরেজিতে প্রশ্ন করুন, বানান ভুল হলেও সমস্যা নেই। ধাপে ধাপে গাইড, অফিসিয়াল ফরম, "
                        "পণ্যের তথ্য এবং কাছের শাখা/এটিএম দেখাতে পারি।",
           "notice": "<b>প্রোটোটাইপ:</b> উত্তর সোনালী ব্যাংক পিএলসির প্রকাশিত তথ্য, ফরম ও শাখা/এটিএম তালিকা থেকে। "
                     "এটি কোনো একাউন্ট দেখতে পারে না। কখনো পিন, পাসওয়ার্ড বা ওটিপি দেবেন না।",
           "chat_tab": "💬 চ্যাট", "mb_tab": "💰 সর্বনিম্ন জমা", "mb_title": "হিসাব খুলতে সর্বনিম্ন জমা",
           "mb_sub": "প্রতিটি হিসাব খুলতে প্রথমবার কত টাকা জমা দিতে হয় (অফিসিয়াল ওয়েবসাইট থেকে)।",
           "shown_for": "এই প্রশ্নের ফলাফল", "did_you_mean": "আপনি কি এটি বোঝাতে চেয়েছেন:", "related": "সম্পর্কিত:",
           "cached": "⚡ তাৎক্ষণিক (মেমরি থেকে)", "sources": "সূত্র", "slow": "খুব দ্রুত প্রশ্ন করছেন। কয়েক সেকেন্ড "
           "অপেক্ষা করে আবার চেষ্টা করুন।", "download": "⬇️ PDF ডাউনলোড", "official": "অফিসিয়াল লিংক ↗",
           "pictures": "🖼️ ছবি দেখুন"},
}


def _lang():
    return st.session_state.get("lang", "en")


def _t(key):
    return TEXT[_lang()][key]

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
    # Only files inside the project's Asset folder can be offered for download.
    root = (config.ROOT / "Asset").resolve()
    real = Path(path).resolve()
    if root not in real.parents:
        raise OSError("not an Asset file")
    with open(real, "rb") as f:
        return f.read()


def _load_css():
    css = (config.ROOT / "Asset" / "css" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _ask(question):
    st.session_state["pending_question"] = question
    st.session_state["page"] = "chat"


def _allowed_now():
    """Rate limit per visitor: at most RATE_LIMIT_QUESTIONS questions in RATE_LIMIT_WINDOW_SECONDS."""
    now = time.time()
    times = [t for t in st.session_state.get("ask_times", []) if now - t < config.RATE_LIMIT_WINDOW_SECONDS]
    if len(times) >= config.RATE_LIMIT_QUESTIONS:
        st.session_state["ask_times"] = times
        return False
    st.session_state["ask_times"] = times + [now]
    return True


# ------------------------------------------------------------------------------ sidebar
def _sidebar():
    with st.sidebar:
        st.markdown("<div class='sb-side-brand'><span class='sb-logo sm'>SB</span> Sonali Bank Assistant</div>",
                    unsafe_allow_html=True)
        if st.button(_t("new"), type="primary", width="stretch", key="new_chat"):
            chat_state.new_chat(st.session_state)
            st.session_state["page"] = "chat"
            st.rerun()

        with st.expander(_t("finder"), expanded=True):
            st.iframe(branch_finder.widget_html(_lang() == "bn"), height=400)

        chats = chat_state.list_chats(st.session_state)
        if chats:
            st.markdown(f"<div class='sb-side-label'>{_t('recent')}</div>", unsafe_allow_html=True)
            for chat_id, chat in chats[:15]:
                is_current = chat_id == st.session_state["current_chat"]
                cols = st.columns([0.84, 0.16])
                if cols[0].button(("💬 " if is_current else "") + chat["title"], key=f"open_{chat_id}", width="stretch",
                                  type="secondary" if is_current else "tertiary"):
                    chat_state.switch(st.session_state, chat_id)
                    st.session_state["page"] = "chat"
                    st.rerun()
                if cols[1].button("🗑", key=f"del_{chat_id}", help="Delete this chat", type="tertiary"):
                    chat_state.delete(st.session_state, chat_id)
                    st.rerun()
            st.download_button(_t("save_chat"), data=chat_state.export_text(st.session_state).encode("utf-8"),
                               file_name="sonali-bank-chat.txt", mime="text/plain", width="stretch",
                               key="save_chat", on_click="ignore")

        st.markdown(f"<div class='sb-side-label'>{_t('try')}</div>", unsafe_allow_html=True)
        for topic, questions in (EXAMPLES_BN if _lang() == "bn" else EXAMPLES).items():
            with st.expander(topic):
                for q in questions:
                    st.button(q, key=f"ex_{q}", on_click=_ask, args=(q,), type="tertiary")
        with st.expander(_t("status")):
            _health()
        st.caption(_t("privacy"))


def _health():
    from Model.answer_cache import size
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
        st.markdown(f"<span class='sb-status-bad'>● Model missing: run <code>ollama pull {html.escape(llm['model'])}</code>"
                    "</span>", unsafe_allow_html=True)
    else:
        st.markdown(f"<span class='sb-status-ok'>● {html.escape(llm['model'])} ready (on this PC)</span>",
                    unsafe_allow_html=True)
    kb = knowledge_base_ready()
    st.markdown(f"<span class='{'sb-status-ok' if kb else 'sb-status-bad'}'>● Knowledge base "
                f"{'ready' if kb else 'not built'}</span>", unsafe_allow_html=True)
    db = config.LOCATIONS_DB.exists()
    st.markdown(f"<span class='{'sb-status-ok' if db else 'sb-status-bad'}'>● Branch/ATM database "
                f"{'ready' if db else 'not built'}</span>", unsafe_allow_html=True)
    web = "on" if config.WEB_LOOKUP else "off"
    st.markdown(f"<span class='sb-status-ok'>● Live website lookup {web} · {size()} answers in memory</span>",
                unsafe_allow_html=True)


# ------------------------------------------------------------------------------ header and pages
def _header():
    cols = st.columns([0.74, 0.26], vertical_alignment="center")
    cols[0].markdown("<div class='sb-title'><div class='sb-logo'>SB</div><div><h1>Sonali Bank AI Assistant</h1>"
                     "<p class='sb-sub'>Accounts • e-Wallet & eSheba • Forms • Deposits • Loans • Branch &amp; ATM finder"
                     "</p></div></div>", unsafe_allow_html=True)
    choice = cols[1].segmented_control("Language", ["English", "বাংলা"], default="বাংলা" if _lang() == "bn" else "English",
                                       key="lang_switch", label_visibility="collapsed")
    new_lang = "bn" if choice == "বাংলা" else "en"
    if new_lang != _lang():
        st.session_state["lang"] = new_lang
        st.rerun()
    pages = {"chat": _t("chat_tab"), "min_balance": _t("mb_tab")}
    current = st.session_state.get("page", "chat")
    picked = st.pills("Page", list(pages.values()), default=pages[current], key=f"page_pills_{current}_{_lang()}",
                      label_visibility="collapsed")
    picked_id = next((k for k, v in pages.items() if v == picked), current)
    if picked_id != current:
        st.session_state["page"] = picked_id
        st.rerun()


def _welcome():
    st.markdown(f"<div class='sb-welcome'><h3>{html.escape(_t('welcome'))}</h3><p>{html.escape(_t('welcome_p'))}</p></div>",
                unsafe_allow_html=True)
    cols = st.columns(3)
    for i, (icon, label, question) in enumerate(QUICK_START_BN if _lang() == "bn" else QUICK_START):
        cols[i % 3].button(f"{icon}  {label}", key=f"qs_{_lang()}_{i}", on_click=_ask, args=(question,), width="stretch")
    st.markdown(f"<div class='sb-notice'>{_t('notice')}</div>", unsafe_allow_html=True)


def _min_balance_page():
    from Model.guides import load_min_balance
    st.markdown(f"<div class='mb-hero'><h2>{html.escape(_t('mb_title'))}</h2><p>{html.escape(_t('mb_sub'))}</p></div>",
                unsafe_allow_html=True)
    st.markdown(min_balance_cards_html(load_min_balance(), _lang() == "bn"), unsafe_allow_html=True)
    st.caption("Source: https://www.sonalibank.com.bd/deposit-scheme/deposit-rd-accounts.php · "
               + ("পরিমাণ পরিবর্তন হতে পারে, শাখায় নিশ্চিত হয়ে নিন।" if _lang() == "bn" else
                  "Amounts can change; please confirm with your branch."))


# ------------------------------------------------------------------------------ messages
def _image(target, image):
    try:
        target.image(image["file"], caption=image.get("caption"), width="stretch")
    except Exception:  # a missing picture must not break the answer
        pass


def _render_reply(reply, key, question=""):
    if reply.get("corrected"):
        st.caption(f"🔎 {_t('shown_for')}: *{plain(reply['corrected'])}*")
    st.markdown(reply["answer"])

    images = reply.get("images") or []
    phones = [i for i in images if not i.get("wide")]
    pages = [i for i in images if i.get("wide")]
    if phones:
        cols = st.columns(3)
        for i, image in enumerate(phones[:3]):
            _image(cols[i], image)
    if pages:
        with st.expander(f"{_t('pictures')} ({len(pages)})", expanded=not phones):
            for image in pages:
                _image(st, image)

    for i, form in enumerate(reply.get("forms") or []):
        cols = st.columns([0.62, 0.38])
        cols[0].markdown(f"<div class='sb-form'>📄 <b>{html.escape(form['title'])}</b><br><span>{html.escape(form.get('title_bn', ''))}"
                         f"</span></div>", unsafe_allow_html=True)
        try:
            cols[1].download_button(_t("download"), data=_file_bytes(form["path"]), file_name=form["file"],
                                    mime="application/pdf", key=f"dl_{key}_{i}", width="stretch", on_click="ignore")
        except OSError:
            pass
        if form.get("url"):
            cols[1].markdown(f"<a class='sb-small-link' href='{html.escape(form['url'])}' target='_blank' "
                             f"rel='noopener noreferrer'>{_t('official')}</a>", unsafe_allow_html=True)

    calls = call_buttons_html(reply["answer"], _t("call"))
    if calls:
        st.markdown(calls, unsafe_allow_html=True)
    if reply.get("links"):
        st.markdown(" · ".join(f"🔗 [{plain(l['label'])}]({l['url']})" for l in reply["links"]))
    if reply.get("notice") and reply.get("status") != "error":
        st.markdown(f"<div class='sb-caution'>⚠️ {html.escape(reply['notice'])}</div>", unsafe_allow_html=True)
    if reply.get("status") == "error" and reply.get("notice"):
        st.caption(reply["notice"])
    if reply.get("sources"):
        items = []
        for s in reply["sources"]:
            label = html.escape(s["title"] + (f" › {s['section']}" if s.get("section") else ""))
            if s.get("page") and str(s.get("url", "")).lower().endswith(".pdf"):
                label += f", page {s['page']}"
            url = html.escape(s.get("url") or "")
            items.append(f"<a href='{url}' target='_blank' rel='noopener noreferrer'>{label}</a>" if url else label)
        st.markdown(f"<div class='sb-source'>📚 <b>{_t('sources')}:</b> " + " · ".join(items) + "</div>",
                    unsafe_allow_html=True)

    suggestions = reply.get("suggestions") or []
    if suggestions:
        label = _t("did_you_mean") if reply.get("status") in ("no_information", "clarify") else _t("related")
        st.markdown(f"<div class='sb-side-label'>{html.escape(label)}</div>", unsafe_allow_html=True)
        cols = st.columns(min(len(suggestions), 2))
        for i, s in enumerate(suggestions):
            cols[i % len(cols)].button(f"↪ {s}", key=f"sg_{key}_{i}", on_click=_ask, args=(s,), width="stretch")

    status = STATUS_LABEL.get(reply.get("status"), "")
    if reply.get("status") == "answered":
        status = ROUTE_LABEL.get(reply.get("route"), status)
    speed = _t("cached") if reply.get("cached") else f"{reply.get('latency_ms', 0) / 1000:.1f} s"
    cols = st.columns([0.78, 0.22], vertical_alignment="center")
    cols[0].markdown(f"<div class='sb-meta'>{html.escape(status)} · {speed}</div>", unsafe_allow_html=True)
    text = (f"Question: {question}\n\n" if question else "") + reply["answer"]
    cols[1].download_button(_t("save"), data=text.encode("utf-8"), file_name="sonali-bank-answer.txt",
                            mime="text/plain", key=f"save_{key}", type="tertiary", on_click="ignore")


def main():
    st.set_page_config(page_title="Sonali Bank AI Assistant", page_icon="🏦", layout="centered",
                       initial_sidebar_state="expanded")
    _load_css()
    _prepare()
    chat_state.ensure(st.session_state)
    _sidebar()
    _header()

    typed = st.chat_input(_t("input"), max_chars=config.MAX_QUESTION_CHARS)
    if typed:
        st.session_state["page"] = "chat"
    if st.session_state.get("page", "chat") == "min_balance":
        _min_balance_page()
        return

    chat = chat_state.current(st.session_state)
    chat_id = st.session_state["current_chat"]
    if not chat["messages"]:
        _welcome()
    previous = ""
    for n, m in enumerate(chat["messages"]):
        with st.chat_message(m["role"], avatar="🏦" if m["role"] == "assistant" else "🙂"):
            if m.get("reply"):
                _render_reply(m["reply"], f"{chat_id}_{n}", previous)
            else:
                st.markdown(plain(m["content"]))
                previous = m["content"]

    question = typed or st.session_state.pop("pending_question", None)
    if not question:
        return
    history = chat_state.history(st.session_state, config.HISTORY_TURNS)
    chat_state.add_message(st.session_state, "user", question)
    with st.chat_message("user", avatar="🙂"):
        st.markdown(plain(question))
    with st.chat_message("assistant", avatar="🏦"):
        if not _allowed_now():
            reply = {"status": "invalid_input", "route": "safety", "answer": _t("slow")}
        else:
            with st.spinner(_t("thinking")):
                try:
                    reply = answer_question(question, history, lang=_lang())
                except Exception:  # the UI must never crash, and must not show internal details
                    import logging
                    logging.exception("answer_question failed")
                    reply = {"status": "error", "answer": "Something went wrong. Please try again."}
        _render_reply(reply, f"{chat_id}_{len(chat['messages'])}", question)
    chat_state.add_message(st.session_state, "assistant", reply["answer"], reply)
    st.rerun()
