"""Phase 7: SARA (Sonali Automated Response Assistant), the Streamlit chat interface.
It only displays; all answering logic is in Controller.answer_question.

Login: the user gives a name and how SARA should address them (nothing is stored; logging out, or 10
minutes without activity, clears everything).
Header: SARA logo, English / বাংলা switch, Chat / Minimum balance pages.
Sidebar: the user, New chat, branch & ATM finder (results while typing), My files, recent chats,
Save chat, example questions and system status.
Message box: file upload (+), voice typing (mic) and voice chat (wave) like ChatGPT, Gemini or Claude.
Answers can show steps, forms, pictures, links and call buttons; warnings and sources are behind a
"!" button; "Did you mean ...?" buttons teach SARA what users mean.
"""
import html
import time
from pathlib import Path

import streamlit as st

import config
from Controller import answer_question
from Controller.guard import AbuseGuard, is_strike
from Controller.file_answers import answer_about_files
from Controller.guide_matcher import is_bangla
from Model.uploads import UploadRejected, read_upload
from View import branch_finder, chat_state
from View.client_extras import extras_html
from View.formatting import call_buttons_html, min_balance_cards_html, plain, speech_text

VOICE_MARK = "\u2063"     # added by the voice chat in front of a spoken question (see View/client_extras.py)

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
           "cached": "⚡ instant (from memory)", "sources": "Sources",
           "locked": "For safety, the chat is paused for {seconds} seconds because of repeated attempts to break "
                     "my rules. Please ask a normal banking question after that.",
           "slow": "You are asking very fast. Please wait a "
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
           "cached": "⚡ তাৎক্ষণিক (মেমরি থেকে)", "sources": "সূত্র",
           "locked": "নিরাপত্তার জন্য বারবার নিয়ম ভাঙার চেষ্টার কারণে চ্যাট {seconds} সেকেন্ড বন্ধ থাকবে। এরপর ব্যাংকিং "
                     "বিষয়ে প্রশ্ন করুন।",
           "slow": "খুব দ্রুত প্রশ্ন করছেন। কয়েক সেকেন্ড "
           "অপেক্ষা করে আবার চেষ্টা করুন।", "download": "⬇️ ডাউনলোড", "official": "অফিসিয়াল লিংক ↗",
           "pictures": "🖼️ ছবি দেখুন"},
}


def _lang():
    return st.session_state.get("lang", "en")


def _t(key):
    return TEXT[_lang()][key]

TEXT["en"].update({
    "login_title": "Welcome to SARA", "login_sub": "Sonali Automated Response Assistant · Your banking help",
    "name": "Your name", "name_ph": "e.g. Mahid Hasan", "address": "How should SARA address you?",
    "sir": "Sir (👨‍💼)", "madam": "Madam (👩‍💼)", "plain": "Just my name (🧑‍💼)", "start": "Start chatting",
    "bad_name": "Please type your name (letters only, 2 to 40 characters).",
    "login_note": "SARA keeps nothing about you: your name, chats and files disappear when you log out or "
                  "after 10 minutes without activity.",
    "logout": "Log out", "logged_out_idle": "You were logged out after 10 minutes without activity. Your chats "
                                            "and files were removed.", "logged_out": "You have logged out. Everything was cleared.",
    "files": "🗂️ My files", "no_files": "Files and photos you attach appear here until you log out.",
    "info": "Warnings and sources", "intro": "Hi {first}, this is **SARA**, your Sonali Bank assistant. How can I help "
                                             "you today{title}?",
    "morning": "Good Morning", "afternoon": "Good Afternoon", "evening": "Good Evening", "night": "Good Night",
    "wait": ["I'm looking for your answer…", "Please wait a bit, I'm almost there…", "Thanks for waiting!"],
    "learned": "🧠 answered from SARA's memory", "file_err": "Some files were not accepted:",
})
TEXT["bn"].update({
    "login_title": "সারা-তে স্বাগতম", "login_sub": "সোনালী অটোমেটেড রেসপন্স অ্যাসিস্ট্যান্ট · স্মার্ট ব্যাংকিং সহকারী",
    "name": "আপনার নাম", "name_ph": "যেমন: মাহিদ হাসান", "address": "সারা আপনাকে কীভাবে সম্বোধন করবে?",
    "sir": "স্যার (👨‍💼)", "madam": "ম্যাডাম (👩‍💼)", "plain": "শুধু নাম (🧑‍💼)", "start": "চ্যাট শুরু করুন",
    "bad_name": "অনুগ্রহ করে আপনার নাম লিখুন (২ থেকে ৪০ অক্ষর)।",
    "login_note": "সারা আপনার কিছুই সংরক্ষণ করে না: লগ আউট করলে বা ১০ মিনিট নিষ্ক্রিয় থাকলে নাম, চ্যাট ও ফাইল মুছে যায়।",
    "logout": "লগ আউট", "logged_out_idle": "১০ মিনিট কোনো কাজ না হওয়ায় আপনাকে লগ আউট করা হয়েছে। চ্যাট ও ফাইল মুছে ফেলা হয়েছে।",
    "logged_out": "আপনি লগ আউট করেছেন। সব তথ্য মুছে ফেলা হয়েছে।",
    "files": "🗂️ আমার ফাইল", "no_files": "সংযুক্ত ফাইল ও ছবি লগ আউট পর্যন্ত এখানে থাকবে।",
    "info": "সতর্কতা ও সূত্র", "intro": "হাই {first}, আমি **সারা**, আপনার সোনালী ব্যাংক সহকারী। আজ আপনাকে কীভাবে "
                                         "সাহায্য করতে পারি{title}?",
    "morning": "শুভ সকাল", "afternoon": "শুভ অপরাহ্ন", "evening": "শুভ সন্ধ্যা", "night": "শুভ রাত্রি",
    "wait": ["আপনার উত্তর খুঁজছি…", "একটু অপেক্ষা করুন, প্রায় হয়ে গেছে…", "অপেক্ষার জন্য ধন্যবাদ!"],
    "learned": "🧠 সারার মেমরি থেকে", "file_err": "কিছু ফাইল গ্রহণ করা যায়নি:",
})
STATUS_LABEL = {"answered": "Answer", "passages": "From bank documents", "location": "Location search",
                "no_information": "Not in documents", "refused": "Safety rule", "clarify": "Needs detail",
                "invalid_input": "Input check", "error": "Error"}
ROUTE_LABEL = {"guide": "Step-by-step guide", "documents": "From bank documents", "location": "Branch/ATM list",
               "web": "Official website (live)", "files": "From your file", "emergency": "Urgent help",
               "small_talk": "SARA"}
SARA_AVATAR = str(config.ROOT / "Asset" / "images" / "sara_avatar.png")
SARA_LOGO = str(config.ROOT / "Asset" / "images" / "sara_logo.png")
USER_AVATAR = {"sir": "👨‍💼", "madam": "👩‍💼", "plain": "🧑‍💼"}
MAX_SESSION_FILES = 20


# ------------------------------------------------------------------------------ setup
@st.cache_resource(show_spinner="Preparing SARA's knowledge (first start only)...")
def _prepare():
    from Model.bootstrap import ensure_ready
    from Model.llm import warm_up
    warm_up()
    try:
        return ensure_ready(log=lambda *_: None)
    except Exception as error:  # shown in the status panel; answers still explain the problem
        return {"error": str(error)}


def _mime(file_name):
    """Download type by extension; only files from Asset/forms are ever offered."""
    return {"doc": "application/msword", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            }.get(file_name.rsplit(".", 1)[-1].lower(), "application/pdf")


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


def _ask(question, learned_from=None):
    st.session_state["pending_question"] = question
    st.session_state["learned_from"] = learned_from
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


def _profile():
    return st.session_state.get("profile")


def _user_avatar():
    return USER_AVATAR.get((_profile() or {}).get("title", "plain"), "🧑‍💼")


def _greeting_word():
    """Morning / afternoon / evening in the visitor's own time zone (from the browser)."""
    from datetime import datetime
    try:
        from zoneinfo import ZoneInfo
        now = datetime.now(ZoneInfo(st.context.timezone)) if st.context.timezone else datetime.now()
    except Exception:
        now = datetime.now()
    hour = now.hour
    key = "morning" if 5 <= hour < 12 else "afternoon" if hour < 17 else "evening" if hour < 22 else "night"
    return _t(key)


def _title_word():
    title = (_profile() or {}).get("title")
    if title == "sir":
        return ", স্যার" if _lang() == "bn" else ", Sir"
    if title == "madam":
        return ", ম্যাডাম" if _lang() == "bn" else ", Madam"
    return ""


def _logout(reason="logged_out"):
    lang = _lang()
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.session_state["lang"] = lang
    st.session_state["flash"] = reason


# ------------------------------------------------------------------------------ login
def _login_page():
    st.markdown("<div class='sara-login'>", unsafe_allow_html=True)
    st.image(SARA_LOGO, width=360)
    flash = st.session_state.pop("flash", None)
    if flash:
        st.info(_t(flash))
    st.markdown(f"<h2 class='sara-login-title'>{html.escape(_t('login_title'))}</h2>"
                f"<p class='sara-login-sub'>{html.escape(_t('login_sub'))}</p>", unsafe_allow_html=True)
    with st.form("login", border=True):
        name = st.text_input(_t("name"), placeholder=_t("name_ph"), max_chars=40)
        title = st.radio(_t("address"), ["sir", "madam", "plain"], format_func=_t, horizontal=True, index=2)
        ok = st.form_submit_button(_t("start"), type="primary", width="stretch")
    st.caption(_t("login_note"))
    st.markdown("</div>", unsafe_allow_html=True)
    if ok:
        clean = " ".join((name or "").split())
        if not (2 <= len(clean) <= 40) or not all(ch.isalpha() or ch in " .'-" for ch in clean):
            st.error(_t("bad_name"))
            return
        st.session_state["profile"] = {"name": clean, "title": title, "since": time.time()}
        st.rerun()


# ------------------------------------------------------------------------------ sidebar
def _sidebar():
    with st.sidebar:
        st.image(SARA_LOGO, width="stretch")
        profile = _profile()
        cols = st.columns([0.68, 0.32], vertical_alignment="center")
        cols[0].markdown(f"<div class='sara-user'>{_user_avatar()} <b>{html.escape(profile['name'])}</b></div>",
                         unsafe_allow_html=True)
        if cols[1].button(_t("logout"), key="logout", type="tertiary"):
            _logout()
            st.rerun()
        if st.button(_t("new"), type="primary", width="stretch", key="new_chat"):
            chat_state.new_chat(st.session_state)
            st.session_state["page"] = "chat"
            st.rerun()

        with st.expander(_t("finder"), expanded=False):
            st.iframe(branch_finder.widget_html(_lang() == "bn"), height=400)

        files = st.session_state.get("files", [])
        with st.expander(f"{_t('files')} ({len(files)})", expanded=False):
            if not files:
                st.caption(_t("no_files"))
            for i, f in enumerate(files):
                if f["kind"] == "image":
                    st.image(f["thumb"], caption=f["name"], width="stretch")
                else:
                    st.markdown(f"📄 **{plain(f['name'])}**" + (f" · {f['pages']} p." if f.get("pages") else ""))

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
                               file_name="sara-chat.txt", mime="text/plain", width="stretch",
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
    st.markdown(f"<span class='sb-status-ok'>● Live website lookup {web} · {size()} answers in fast memory</span>",
                unsafe_allow_html=True)


# ------------------------------------------------------------------------------ header and pages
def _language_switch(target):
    choice = target.segmented_control("Language", ["English", "বাংলা"], default="বাংলা" if _lang() == "bn" else "English",
                                      key=f"lang_switch_{'in' if _profile() else 'out'}", label_visibility="collapsed")
    new_lang = "bn" if choice == "বাংলা" else "en"
    if choice and new_lang != _lang():
        st.session_state["lang"] = new_lang
        st.rerun()


def _header():
    cols = st.columns([0.72, 0.28], vertical_alignment="center")
    cols[0].markdown("<div class='sb-title'><div><h1>SARA <span class='sara-ai'>AI</span></h1>"
                     "<p class='sb-sub'>Sonali Automated Response Assistant · Sonali Bank PLC</p></div></div>",
                     unsafe_allow_html=True)
    _language_switch(cols[1])
    pages = {"chat": _t("chat_tab"), "min_balance": _t("mb_tab")}
    current = st.session_state.get("page", "chat")
    picked = st.pills("Page", list(pages.values()), default=pages[current], key=f"page_pills_{current}_{_lang()}",
                      label_visibility="collapsed")
    picked_id = next((k for k, v in pages.items() if v == picked), current)
    if picked_id != current:
        st.session_state["page"] = picked_id
        st.rerun()


def _welcome():
    profile = _profile()
    first = profile["name"].split()[0]
    st.markdown(f"<div class='sara-hello'>{html.escape(_greeting_word())}, {html.escape(profile['name'])}"
                f"{html.escape(_title_word().replace(', ', ' ') if _title_word() else '')} 👋</div>",
                unsafe_allow_html=True)
    with st.chat_message("assistant", avatar=SARA_AVATAR):
        intro = _t("intro").format(first=plain(first), title=_title_word())
        st.markdown(intro)
        st.markdown(f"<span class='sara-say' data-key='intro_{st.session_state['current_chat']}' "
                    f"data-say='{html.escape(speech_text(intro))}'></span>", unsafe_allow_html=True)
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


def _waiting_html():
    lines = "".join(f"<span>{html.escape(t)}</span>" for t in _t("wait"))
    return (f"<div class='sara-wait'><span class='sara-dots'><i></i><i></i><i></i></span>"
            f"<span class='sara-wait-msgs'>{lines}</span></div>")


# ------------------------------------------------------------------------------ messages
def _image(target, image):
    try:
        target.image(image["file"], caption=image.get("caption"), width=200 if image.get("small") else "stretch")
    except Exception:  # a missing picture must not break the answer
        pass


def _render_reply(reply, key, question=""):
    if reply.get("corrected"):
        st.caption(f"🔎 {_t('shown_for')}: *{plain(reply['corrected'])}*")
    st.markdown(reply["answer"])
    say = reply.get("say") or speech_text(reply["answer"], 300)
    st.markdown(f"<span class='sara-say' data-key='{html.escape(key)}' "
                f"data-say='{html.escape(say)}'></span>", unsafe_allow_html=True)

    images = reply.get("images") or []
    phones = [i for i in images if not i.get("wide")]
    pages = [i for i in images if i.get("wide")]
    if phones and all(i.get("small") for i in phones):
        for image in phones:
            _image(st, image)
    elif phones:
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
                                    mime=_mime(form["file"]), key=f"dl_{key}_{i}", width="stretch", on_click="ignore")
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

    suggestions = reply.get("suggestions") or []
    unclear = reply.get("status") in ("no_information", "clarify") or "best guess" in (reply.get("notice") or "")
    if suggestions:
        label = _t("did_you_mean") if unclear else _t("related")
        st.markdown(f"<div class='sb-side-label'>{html.escape(label)}</div>", unsafe_allow_html=True)
        cols = st.columns(min(len(suggestions), 2))
        for i, s in enumerate(suggestions):
            cols[i % len(cols)].button(f"↪ {s}", key=f"sg_{key}_{i}", on_click=_ask,
                                       args=(s, question if unclear and question else None), width="stretch")

    status = STATUS_LABEL.get(reply.get("status"), "")
    if reply.get("status") == "answered":
        status = ROUTE_LABEL.get(reply.get("route"), status)
    if reply.get("learned"):
        speed = _t("learned")
    elif reply.get("cached"):
        speed = _t("cached")
    else:
        speed = f"{reply.get('latency_ms', 0) / 1000:.1f} s"
    has_info = reply.get("notice") or reply.get("sources")
    cols = st.columns([0.86, 0.14] if has_info else [1], vertical_alignment="center")
    cols[0].markdown(f"<div class='sb-meta'>{html.escape(status)} · {speed}</div>", unsafe_allow_html=True)
    if has_info:
        with cols[1].popover("!", help=_t("info"), type="tertiary"):
            _info(reply)


def _info(reply):
    """Warnings and sources, shown only when the user taps the "!" button."""
    if reply.get("notice"):
        st.markdown(f"<div class='sb-caution'>⚠️ {html.escape(reply['notice'])}</div>", unsafe_allow_html=True)
    if reply.get("sources"):
        items = []
        for s in reply["sources"]:
            label = html.escape(s["title"] + (f" › {s['section']}" if s.get("section") else ""))
            if s.get("page") and str(s.get("url", "")).lower().endswith(".pdf"):
                label += f", page {s['page']}"
            url = html.escape(s.get("url") or "") if str(s.get("url") or "").startswith("https://") else ""
            items.append(f"<a href='{url}' target='_blank' rel='noopener noreferrer'>{label}</a>" if url else label)
        st.markdown(f"<div class='sb-source'>📚 <b>{_t('sources')}:</b> " + " · ".join(items) + "</div>",
                    unsafe_allow_html=True)


def _read_files(uploaded):
    """Check and read attached files; keep them in this session only."""
    accepted, rejected = [], []
    files = st.session_state.setdefault("files", [])
    for f in uploaded or []:
        try:
            item = read_upload(f.name, f.getvalue())
        except UploadRejected as error:
            rejected.append(str(error))
            continue
        accepted.append(item)
    files.extend(accepted)
    del files[:-MAX_SESSION_FILES]
    return accepted, rejected


def _file_generate():
    from Model.llm import generate, status
    try:
        llm = status()
        if llm["provider"] == "none" or (llm["provider"] == "ollama" and not llm.get("model_ready")):
            return None
    except Exception:
        return None
    return generate


def main():
    st.set_page_config(page_title="SARA · Sonali Bank AI Assistant", page_icon=SARA_AVATAR, layout="centered",
                       initial_sidebar_state="auto")
    _load_css()
    if st.query_params.get("logout"):
        reason = "logged_out_idle" if st.query_params.get("logout") == "idle" else "logged_out"
        _logout(reason)
        st.query_params.clear()
    first = (_profile() or {}).get("name", "").split(" ")[0]
    st.iframe(extras_html(_lang(), bool(_profile()), first,
                          {"files": _t("files"), "mb": _t("mb_tab"), "chat": _t("chat_tab")}), height=1)
    if not _profile():
        cols = st.columns([0.7, 0.3])
        _language_switch(cols[1])
        _login_page()
        return
    _prepare()
    chat_state.ensure(st.session_state)
    _sidebar()
    _header()

    sent = st.chat_input(_t("input"), max_chars=config.MAX_QUESTION_CHARS, accept_file="multiple",
                         file_type=config.UPLOAD_TYPES, max_upload_size=config.UPLOAD_MAX_MB)
    typed, uploads = (sent.text, sent.files) if sent is not None else (None, [])
    if sent is not None:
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
        is_user = m["role"] == "user"
        with st.chat_message(m["role"], avatar=_user_avatar() if is_user else SARA_AVATAR):
            if m.get("reply"):
                _render_reply(m["reply"], f"{chat_id}_{n}", previous)
            else:
                st.markdown(plain(m["content"]))
                previous = m["content"]

    fast = bool(typed and typed.startswith(VOICE_MARK))      # asked in voice chat: a quick, short answer
    question = (typed or "").replace(VOICE_MARK, "").strip() or None
    learned_from = None
    if question is None and not uploads:
        question = st.session_state.pop("pending_question", None)
        learned_from = st.session_state.pop("learned_from", None)
    if not question and not uploads:
        return

    new_files, rejected = _read_files(uploads)
    shown = question or ""
    if uploads:
        shown = (shown + "\n\n" if shown else "") + "📎 " + ", ".join(f.name for f in uploads)
    history = chat_state.history(st.session_state, config.HISTORY_TURNS)
    chat_state.add_message(st.session_state, "user", shown)
    with st.chat_message("user", avatar=_user_avatar()):
        st.markdown(plain(shown))
    with st.chat_message("assistant", avatar=SARA_AVATAR):
        waiting = st.empty()
        abuse = AbuseGuard(st.session_state)
        if abuse.locked_seconds():
            reply = {"status": "refused", "route": "safety",
                     "answer": _t("locked").format(seconds=abuse.locked_seconds())}
        elif not _allowed_now():
            reply = {"status": "invalid_input", "route": "safety", "answer": _t("slow")}
        else:
            waiting.markdown(_waiting_html(), unsafe_allow_html=True)
            try:
                if uploads:
                    bangla = _lang() == "bn" or is_bangla(question or "")
                    reply = answer_about_files(question or "", new_files, _file_generate(), bangla)
                    if rejected:
                        reply["answer"] = (reply["answer"] + "\n\n" if new_files else "") + _t("file_err") + "\n" + \
                            "\n".join(f"- {plain(r)}" for r in rejected)
                        if not new_files:
                            reply["status"] = "invalid_input"
                else:
                    reply = answer_question(question, history, lang=_lang(), learned_from=learned_from, fast=fast)
                if is_strike(reply) and abuse.strike():     # repeated attacks: pause the chat for a while
                    reply["answer"] += "\n\n" + _t("locked").format(seconds=abuse.locked_seconds())
            except Exception:  # the UI must never crash, and must not show internal details
                import logging
                logging.exception("answering failed")
                reply = {"status": "error", "answer": "Something went wrong. Please try again."}
        waiting.empty()
        _render_reply(reply, f"{chat_id}_{len(chat['messages'])}", question or "")
    chat_state.add_message(st.session_state, "assistant", reply["answer"], reply)
    st.rerun()
