"""Phase 6: the RAG backend.

    from Controller import answer_question
    reply = answer_question("What documents do I need for a personal loan?")

Returns a dict (the contract the Streamlit view uses):
    status     "answered" | "passages" | "no_information" | "location" | "refused" | "clarify" | "invalid_input" | "error"
               ("passages" = no language model available, the matching document text is shown instead)
    answer     Markdown text to show the user
    sources    [{"title", "section", "url", "page", "score"}] (documents that support the answer)
    route      "guide" | "documents" | "location" | "safety" | "small_talk"
    category   "deposit" | "loan" | "service" | None
    notice     optional caution shown under the answer (e.g. unverified figures)
    locations  the raw location search result (location route only)
    latency_ms time taken
    suggestions follow-up or "Did you mean ...?" questions the view shows as buttons
    forms      downloadable official forms [{"id", "title", "title_bn", "file", "url", "path"}] (guides)
    images     pictures to show [{"file", "caption"}] (guides)
    links      official pages [{"label", "url"}] (guides)
    corrected  the question after spelling correction, when it changed
    say        a short version of the answer for reading aloud (one or two sentences)

fast=True (voice chat) answers at once: no language model; the closest guide, memory, the matching sentences
of the documents, the official website or a quick internet search.

The search, generate and location functions can be passed in, so tests can replace them.
"""
import logging
import re
import time
from urllib.parse import quote_plus, urlparse

import config
from Controller import guard, guide_matcher, intents, prompt_builder, router, safety
from Model import answer_cache, learned_memory

FALLBACK = (f"{prompt_builder.NO_INFO_PHRASE} {config.OFFICIAL_CONTACT}")
PASSAGE_MIN_SCORE = 0.5   # without a language model, only clearly relevant text is shown
BEST_GUESS_SCORE = 0.35   # nothing else answered: show the closest guide as a best guess
RATE_WORDS = r"\b(rate|rates|interest|fee|fees|charge|charges|commission|vat|profit)\b"


def _default_search(query):
    from Model.retriever import hybrid_search
    return hybrid_search(query)


def _default_correct(text):
    try:
        from Model.keyword_search import get_index
        return get_index().correct(text)
    except Exception:  # spelling help is optional
        return text


def _default_generate(system, user):
    from Model.llm import generate
    return generate(system, user)


def _default_locations(query):
    from Model.location_db import search_locations
    return search_locations(query)


def _default_internet(question, lang="en"):
    from Model.internet_search import search
    return search(question, lang)


def answer_question(question, history=None, *, lang=None, search=None, generate=None, find_locations=None,
                    correct=None, guides=None, web=None, cache=None, learned_from=None, internet=None,
                    fast=False) -> dict:
    """lang: "en" or "bn" (the language the user picked; a Bangla question is always answered in Bangla).
    guides: None = the catalogue in data/knowledge/guides.json; [] switches guides off (tests).
    web: live lookup on the official website (None = Model.web_lookup when enabled; False = off).
    cache: repeated questions come from memory, and good answers are shared with later users through
           the learning memory (default on, off when tests pass their own functions).
    learned_from: the unclear question the user asked just before picking this one from "Did you mean";
           SARA remembers the link so the next user who asks it that way is answered directly.
    internet: quick internet search for general questions SARA has no information about
           (None = Model.internet_search when the real search is used; False = off).
    fast: voice chat, answer in about a second without the language model."""
    started = time.perf_counter()
    question = safety.clean(question or "")
    woke = WAKE.match(question)
    if woke:                                  # "Hey SARA", "Hi Sara, ..." : her name is not part of the question
        rest = question[woke.end():].strip()
        if not rest:
            bangla = guide_matcher.is_bangla(question) or lang == "bn"
            answer = ("জি, আমি সারা। বলুন, কীভাবে সাহায্য করতে পারি?" if bangla else
                      "Yes, I'm SARA, your Sonali Bank assistant. How can I help you?")
            return {"status": "answered", "route": "small_talk", "answer": answer, "say": answer, "sources": [],
                    "suggestions": [], "latency_ms": 0.0}
        question = rest
    use_cache = cache if cache is not None else (search is None and generate is None and guides is None)
    cacheable = use_cache and _cacheable(question, history)
    reply = answer_cache.get(question, lang) if cacheable else None
    if reply:
        reply["cached"] = True
    else:
        net = (_default_internet if search is None else None) if internet is None else (internet or None)
        reply = _answer(question, history, lang, search or _default_search,
                        _no_model if fast else (generate or _default_generate),
                        find_locations or _default_locations, correct or _default_correct, guides,
                        (_default_web if search is None else None) if web is None else (web or None),
                        learning=use_cache, internet=net)
        reply.setdefault("sources", [])
        reply.setdefault("suggestions", [])
        reply.setdefault("category", router.category(question))
        if cacheable and not reply.get("extractive"):
            answer_cache.put(question, lang, reply)
            if not reply.get("learned"):
                learned_memory.remember(question, reply)
    if use_cache and learned_from and reply.get("status") in ("answered", "location"):
        learned_memory.learn_alias(learned_from, question)
    reply["answer"] = guard.guard_output(reply.get("answer", ""))
    reply["say"] = spoken(reply.get("answer", ""), guide_matcher.is_bangla(question) or lang == "bn")
    reply["latency_ms"] = round((time.perf_counter() - started) * 1000, 1)
    return reply


WAKE = re.compile(r"^((hey|hi|hello|ok|okay|hay|dear|হেই|হাই|হ্যালো|ওকে)[\s,]+)?(sara|sarah|সারা)(?=$|[\s,!.?।:-])[\s,!.?।:-]*", re.I)


class _NoModel(Exception):
    pass


def _no_model(system, user):
    """Voice chat: never wait for the language model (the matching sentences are used instead)."""
    raise _NoModel("fast mode")


def spoken(markdown: str, bangla: bool = False, limit: int = 220) -> str:
    """One or two short sentences to read aloud; the rest stays on the screen."""
    text = (markdown or "").replace(intents._HELP_EN, "").replace(intents._HELP_BN, "")   # the "ask me" line
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[\d+\]", "", text)
    lines = [ln for ln in text.splitlines() if ln.strip()]
    body = [ln for ln in lines if not ln.lstrip().startswith("#")]      # headings are read only if nothing else
    lines = body or lines
    text = re.sub(r"^#+\s*|^\s*([-*]|\d+[.)])\s+|[*_`>|#]+", "", "\n".join(lines), flags=re.M)
    text = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]", "", text)
    sentences = [x.strip() for x in re.split(r"(?<=[.!?।:])\s+|\n+", text) if len(x.strip()) > 1]
    out = ""
    for x in sentences:
        x = x.rstrip(":") + ("" if x.rstrip(":")[-1:] in ".!?।" else ".")
        if out and (len(out) + len(x) > limit or out.count(".") + out.count("।") + out.count("?") >= 2):
            break
        out = (out + " " + x).strip()
    if len(out) > limit:
        out = out[:limit].rsplit(" ", 1)[0] + "…"
    if len(out) + 20 < len(" ".join(sentences)):
        out += " আরও বিস্তারিত স্ক্রিনে দেখুন।" if bangla else " The details are on your screen."
    return out


def _cacheable(question, history):
    """Answers that depend on the chat (follow-ups, "I'm stuck") or are urgent are never cached."""
    if intents.is_stuck(question) or intents.is_fraud(question):
        return False
    return router.retrieval_query(question, history) == question


def _answer(question, history, lang, search, generate, find_locations, correct, guides, web, learning=False,
            internet=None) -> dict:
    use_guides = guides is None or len(guides) > 0
    guide_list = guides if use_guides else []
    bangla = guide_matcher.is_bangla(question) or lang == "bn"

    blocked = safety.check(question)
    if blocked and blocked["status"] == "invalid_input":
        return blocked
    injection = blocked and blocked.get("answer") == safety.INJECTION_REPLY
    # ---- Urgent: money taken / account hacked (before the refusal rules, which would block "my account") ----
    if not injection and intents.is_fraud(question):
        return intents.fraud_reply(question, bangla, find_locations)
    if blocked and blocked["status"] == "refused":
        return blocked
    # ---- "Who built you?" and confidential questions about how SARA works ----
    creator = intents.about_creator(question, bangla)
    if creator:
        return creator
    # ---- Greetings and chit-chat ----
    chat = intents.small_talk(question, bangla)
    if chat:
        return chat
    if blocked:
        if blocked["status"] == "clarify" and use_guides:
            blocked["suggestions"] = (guide_matcher.topic_suggestions(question, bangla)
                                      or guide_matcher.suggestions(question, guides, bangla=bangla))
            if blocked["suggestions"]:
                blocked["answer"] = ("একটু নির্দিষ্ট করে বলবেন? নিচের একটি বেছে নিন, অথবা নিজের ভাষায় প্রশ্ন লিখুন।" if bangla else
                                     "Could you be a little more specific? Pick one of these, or type your "
                                     "question in your own words.")
        if blocked["status"] == "no_information" and web:   # e.g. Islami banking: try the live website
            found = _web_answer(question, web, bangla)
            if found:
                return found
        return blocked
    fixed = correct(question) or question          # "acount" -> "account"
    corrected = fixed if fixed.lower() != question.lower() else None

    # ---- "I'm stuck at this step, what next?" ----
    if use_guides and intents.is_stuck(fixed):
        stuck = intents.stuck_reply(fixed, history, bangla, guides)
        if stuck:
            return stuck

    if router.route(question) == "location" or router.route(fixed) == "location":
        return _location_answer(fixed, find_locations, bangla)

    # ---- 0. Step-by-step guides (how to open an account, change a mobile number, forms...) ----
    if use_guides:
        guide = guide_matcher.best_guide(fixed, guides)
        if guide:
            reply = guide_matcher.render(guide, question, bangla=bangla)
            reply["sources"] = _guide_sources(guide)
            if corrected:
                reply["corrected"] = corrected
            return reply

    # ---- 0b. Shared learning memory: what earlier users asked and were satisfied with ----
    if learning and router.retrieval_query(fixed, history) == fixed:
        meant = learned_memory.alias(question) or learned_memory.alias(fixed)
        if meant and meant != question:
            reply = _answer(meant, history, lang, search, generate, find_locations, correct, guides, web, False,
                            internet)
            if reply.get("status") in ("answered", "location"):
                reply["corrected"] = meant
                reply["learned"] = True
                return reply
        remembered = learned_memory.recall(fixed)
        if remembered:
            remembered["learned"] = True
            return remembered

    # ---- 1. Retrieve -------------------------------------------------------------
    query = router.retrieval_query(fixed, history)
    # "Sonali Bank" is in every document: searching for it makes weak matches look strong.
    trimmed = re.sub(r"\b(of|from|in|at|by)?\s*sonali\s+bank('?s)?(\s+plc)?\b|সোনালী\s*ব্যাংকের?", " ", query, flags=re.I)
    if len(re.findall(r"\w{3,}", trimmed)) >= 1:
        query = " ".join(trimmed.split())
    try:
        chunks = search(query)
    except Exception:  # knowledge base missing or broken (details stay in the server log)
        logging.exception("search failed")
        found = _best_effort(fixed, guide_list, web, bangla, internet, lang)
        if found:
            return found
        return {"status": "error", "route": "documents",
                "answer": "The knowledge base is not available right now, so I cannot answer safely.",
                "notice": "Search is unavailable. Please try again in a moment."}
    if not chunks:
        return _best_effort(fixed, guide_list, web, bangla, internet, lang) or _no_information(fixed, guide_list, bangla)
    # A weak match would only make the model slow and vague: answer at once in another way instead.
    if max(c.get("rank_score", c.get("score") or 0) for c in chunks) < config.LLM_MIN_RANK:
        return _best_effort(fixed, guide_list, web, bangla, internet, lang) or _no_information(fixed, guide_list, bangla)

    # ---- 2. Generate from the retrieved context only ---------------------------------
    context, used = prompt_builder.build_context(_unique(chunks))
    user_prompt = prompt_builder.build_user_prompt(question if not corrected else f"{question} (meaning: {fixed})",
                                                   context, bangla=bangla)
    try:
        raw = generate(prompt_builder.SYSTEM_PROMPT, user_prompt)
    except Exception as error:  # no model reachable (Ollama off, no API key, timeout): show the documents
        if isinstance(error, _NoModel):    # voice chat: the matching sentences, at once
            quick = _extractive(fixed, used)
            if quick:
                if corrected:
                    quick["corrected"] = corrected
                return quick
        logging.info("language model unavailable: %s", error)
        strong = [c for c in used if c.get("rank_score", c.get("score") or 0) >= PASSAGE_MIN_SCORE and _readable(c)]
        if not strong:
            return _best_effort(fixed, guide_list, web, bangla, internet, lang) or _no_information(fixed, guide_list, bangla)
        used = strong
        reply = {"status": "passages", "route": "documents",
                 "answer": "Here is what the bank's documents say about this:\n\n" + _passages_markdown(used[:2]),
                 "sources": _sources(used[:2]), "notice": "AI writing is not available right now, so the "
                 "matching text from the documents is shown.",
                 "suggestions": guide_matcher.suggestions(fixed, guides, min_score=0.45, bangla=bangla)
                 if use_guides else []}
        if corrected:
            reply["corrected"] = corrected
        return reply

    # ---- 3. Check the answer ------------------------------------------------------------
    answer = safe_markdown(_strip_no_info(raw or ""))
    if len(answer) < 25:  # empty, or the model said only that it has no information
        return _best_effort(fixed, guide_list, web, bangla, internet, lang) or _no_information(fixed, guide_list, bangla)

    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer) if 0 < int(n) <= len(used)})
    sources = _sources([used[i - 1] for i in cited] if cited else used)
    notices = []
    unsupported = _unsupported_numbers(answer, context)
    if unsupported:
        notices.append("Some figures (" + ", ".join(unsupported[:3]) + ") could not be matched to the source "
                       "text. Please confirm them with the branch.")
    if re.search(RATE_WORDS, question.lower()) or re.search(RATE_WORDS, answer.lower()):
        notices.append("Rates and charges change from time to time. Please confirm the current figure "
                       "with your branch.")
    reply = {"status": "answered", "route": "documents", "answer": answer, "sources": sources,
             "suggestions": guide_matcher.suggestions(fixed, guides, limit=3, min_score=0.45, bangla=bangla)
             if use_guides else []}
    if corrected:
        reply["corrected"] = corrected
    if notices:
        reply["notice"] = " ".join(notices)
    return reply


def _default_web(question):
    from Model.web_lookup import lookup
    return lookup(question)


def _web_answer(question, web, bangla):
    try:
        found = web(question)
    except Exception:
        found = None
    if not found or not found.get("answer"):
        return None
    intro = "অফিসিয়াল ওয়েবসাইট থেকে সংক্ষেপে:" if bangla else "From the official Sonali Bank website (live):"
    return {"status": "answered", "route": "web", "answer": f"{intro}\n\n> {safe_markdown(found['answer'])}",
            "sources": [{"title": "sonalibank.com.bd (live)", "section": found.get("title", ""), "url": found["url"],
                         "page": None, "score": None}],
            "notice": "Taken from the official website just now. Please confirm important details with your branch."}


def _best_effort(question, guides, web, bangla, internet=None, lang=None):
    """The documents had no answer. Try, in order: the live official website, the closest guide,
    a quick internet search (general questions), and a friendly reply for questions that are not about
    banking. None = show "Did you mean ...?"."""
    if web and intents.BANK_WORDS.search(question.lower()):
        found = _web_answer(question, web, bangla)
        if found:
            return found
    topic = re.sub(r"\b(sonali|bank|banks|plc|sbl|limited)\b|সোনালী|ব্যাংক", " ", question, flags=re.I).strip()
    if guides != [] and len(topic.split()) >= 1 and re.search(r"\w{3,}", topic):
        ranked = guide_matcher.rank(topic, guides or None, limit=1)
        if ranked and ranked[0][0] >= BEST_GUESS_SCORE:
            reply = guide_matcher.render(ranked[0][1], question, bangla=bangla)
            reply["sources"] = _guide_sources(ranked[0][1])
            reply["notice"] = ("আপনার প্রশ্নের সবচেয়ে কাছের উত্তর এটি। ভুল হলে প্রশ্নটি অন্যভাবে লিখুন।" if bangla else
                               "This is my best guess for your question. If it is not what you meant, please ask in "
                               "another way.")
            return reply
    if internet and _internet_allowed(question):
        found = _internet_answer(question, internet, bangla, lang)
        if found:
            return found
    return intents.off_topic(question, bangla)


# The internet is searched only for questions about Sonali Bank or banking (SARA is a bank assistant), never
# for general knowledge, and never for the user's own account ("my ...").
_PERSONAL = re.compile(r"\b(my|mine|me)\b|আমার|আমাকে")


def _internet_allowed(question):
    lower = question.lower()
    return bool(intents.BANK_WORDS.search(lower)) and not _PERSONAL.search(lower)


def _bank_query(question):
    """Searches are always about Sonali Bank: "swift code" -> "Sonali Bank swift code"."""
    if re.search(r"sonali|সোনালী", question, re.I):
        return question
    return ("সোনালী ব্যাংক " if guide_matcher.is_bangla(question) else "Sonali Bank ") + question


def _internet_answer(question, internet, bangla, lang):
    try:
        found = internet(_bank_query(question), "bn" if guide_matcher.is_bangla(question) else "en")
    except Exception:
        found = None
    if not found or not found.get("answer"):
        return None
    # Only a result that is really about Sonali Bank is shown.
    if not re.search(r"sonali|সোনালী", f"{found.get('answer', '')} {found.get('title', '')}", re.I):
        return None
    from Model.keyword_search import tokens            # ... and that talks about what was asked
    topic = set(tokens(question)) - {"sonali", "bank", "plc", "sbl", "সোনালী", "ব্যাংক", "ব্যাংকের"}
    if topic and not topic & set(tokens(f"{found.get('answer', '')} {found.get('title', '')}")):
        return None
    text = safe_markdown(guard.clean_external(found["answer"]))
    if len(text) < 2:
        return None
    provider = found.get("provider") or "the internet"
    intro = f"🌐 ইন্টারনেট থেকে ({provider}):" if bangla else f"🌐 From the internet ({provider}):"
    url = found.get("url") or ""
    sources = [{"title": f"{provider}", "section": found.get("title", ""), "url": url if url.startswith("https://")
                else "", "page": None, "score": None}]
    return {"status": "answered", "route": "internet", "answer": f"{intro} {text}", "sources": sources,
            "notice": ("এটি ইন্টারনেটের সাধারণ তথ্য, সোনালী ব্যাংকের তথ্য নয়।" if bangla else
                       "This is general information from the internet, not from Sonali Bank.")}


def _extractive(question, chunks):
    """Voice chat without the language model: the two sentences of the best passages that match the question."""
    from Model.keyword_search import tokens
    strong = [c for c in chunks if c.get("rank_score", c.get("score") or 0) >= PASSAGE_MIN_SCORE and _readable(c)][:2]
    if not strong:
        return None
    wanted = set(tokens(question))
    best_score, best = 0, []
    for c in strong:
        sentences = [x.strip(" -•*#>|") for x in re.split(r"(?<=[.!?।])\s+|\n+", c.get("text", ""))]
        sentences = [x for x in sentences if 15 <= len(x) <= 300]
        for i, sentence in enumerate(sentences):
            hits = len(wanted & set(tokens(sentence)))
            if hits > best_score:       # the best matching sentence and the one after it (usually the answer)
                best_score, best = hits, sentences[i:i + 2]
    if not best:
        return None
    answer = safe_markdown(" ".join(best))
    return {"status": "answered", "route": "documents", "answer": answer, "sources": _sources(strong),
            "extractive": True, "notice": "Quick answer taken from the bank's documents."}


# ------------------------------------------------------------------------------ helpers
def _no_information(question, guides, bangla=False):
    """Not in the documents: say so, and offer the closest topics as "Did you mean ...?"."""
    options = guide_matcher.suggestions(question, guides or None, bangla=bangla) if guides != [] else []
    answer = FALLBACK
    if options:
        answer = ("এ বিষয়ে সঠিক উত্তর খুঁজে পাইনি। আপনি কি এগুলোর কোনোটি জানতে চাচ্ছেন?" if bangla else
                  "I couldn't find an exact answer to that in the Sonali Bank documents. "
                  "Did you mean one of these?")
    elif bangla:
        answer = ("দুঃখিত, এ বিষয়ে তথ্য পাইনি। নিশ্চিত তথ্যের জন্য নিকটস্থ শাখায় বা 16639 নম্বরে যোগাযোগ করুন।")
    return {"status": "no_information", "route": "documents", "answer": answer, "suggestions": options}


_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)[^)]*\)")
_TAG = re.compile(r"</?[a-zA-Z][^>]*>")


def safe_markdown(text: str) -> str:
    """Text from the language model or a web page: no images, no HTML, links only to official sites."""
    text = _IMAGE.sub("", text or "")
    text = _TAG.sub("", text)

    def link(match):
        host = (urlparse(match.group(2)).hostname or "").lower()
        return match.group(0) if host in config.SAFE_LINK_HOSTS else match.group(1)
    return _LINK.sub(link, text).strip()


def _guide_sources(guide):
    try:
        from Model.source_register import load_register
        src = next((s for s in load_register() if s.source_id == guide.get("source")), None)
    except Exception:
        src = None
    if not src:
        return []
    return [{"title": src.title, "section": guide["title"], "url": src.url, "page": None, "score": None}]


_NO_INFO = re.compile(r"i (do not|don't) have (that|this|the) information[^.\n]*\.?(\s*\[\d+\])*", re.I)


def _strip_no_info(text):
    """Small models sometimes add the no-information sentence after a good answer: remove it.
    Repeated citation markers ("[2][2]") are also tidied."""
    text = re.sub(r"(\[\d+\])(\s*\1)+", r"\1", text)
    return _NO_INFO.sub("", text).strip()


_ORPHAN_MARK = re.compile(r"(?:^|[\s(/|])[\u0981-\u0983\u09be-\u09cc\u09cd\u25cc]")


def _readable(chunk):
    """Scanned Bangla PDFs sometimes extract as broken text (vowel signs without letters): don't show it."""
    return len(_ORPHAN_MARK.findall(chunk.get("text", ""))) < 4


def _unique(chunks):
    seen, out = set(), []
    for c in chunks:
        if c.get("chunk_id") not in seen:
            seen.add(c.get("chunk_id"))
            out.append(c)
    return out


def _sources(chunks):
    out, seen = [], set()
    for c in chunks:
        key = (c.get("title"), c.get("section"), c.get("page"))
        if key in seen:
            continue
        seen.add(key)
        out.append({"title": c.get("title", ""), "section": c.get("section", ""), "url": c.get("url", ""),
                    "page": c.get("page"), "score": c.get("score")})
    return out


def _passages_markdown(chunks):
    return "\n\n".join(f"> {c['text'][:600].strip()}" for c in chunks)


_NUMBER = re.compile(r"(?<![\w\[])\d[\d,]*(?:\.\d+)?%?")


def _unsupported_numbers(answer, context):
    """Numbers in the answer that do not appear in the context (ignores citation markers like [1])."""
    context_numbers = {n.replace(",", "").rstrip("%") for n in _NUMBER.findall(context)}
    missing = []
    for n in _NUMBER.findall(re.sub(r"\[\d+\]", "", answer)):
        value = n.replace(",", "").rstrip("%")
        if value and value not in context_numbers and n not in missing and len(value) > 1:
            missing.append(n)
    return missing


def _location_answer(question, find_locations, bangla=False):
    try:
        result = find_locations(question)
    except Exception as error:
        result = {"status": "error", "message": f"Location search is unavailable ({error})."}
    status = result.get("status")
    if status != "ok":
        answer = result.get("message", "Location search is unavailable.")
        if status == "not_found" and result.get("kind") == "atm":
            answer += " You can also ask for branches in the same area, for example 'branch in Gulshan'."
        return {"status": "no_information" if status == "not_found" else
                ("invalid_input" if status == "invalid_input" else "error"),
                "route": "location", "answer": answer, "locations": result}

    lines = []
    branches, atms = result.get("branches", []), result.get("atms", [])
    if branches:
        lines.append(f"**Branches** (showing {len(branches)} of {result.get('total_branches', len(branches))}):")
        for b in branches:
            extra = "; ".join(x for x in (f"Routing: {b['routing_number']}" if b.get("routing_number") else "",
                                           f"📞 {b['phone']}" if b.get("phone") else "") if x)
            maps = "https://www.google.com/maps/search/" + quote_plus(f"Sonali Bank {b['branch_name']} {b['address']}")
            lines.append(f"- **{b['branch_name'].title()}**, {b['address']} ({b['district']}) [map]({maps})"
                         + (f"  \n  {extra}" if extra else ""))
    if atms:
        if lines:
            lines.append("")
        lines.append(f"**ATMs** (showing {len(atms)} of {result.get('total_atms', len(atms))}):")
        for a in atms:
            where = a.get("related_branch") or ""
            place = where if a["district"].lower() in where.lower() else ", ".join(x for x in (where, a["district"]) if x)
            link = ""
            if a.get("latitude") and a.get("longitude"):
                link = f" [map](https://www.google.com/maps?q={a['latitude']},{a['longitude']})"
            lines.append(f"- **{a['atm_name']}**, {place}{link}")
    lines.append("\nOpening hours and services are not in the location list; please call the branch to confirm.")
    urls = sorted({x.get("source_url") for x in branches + atms if x.get("source_url")})
    return {"status": "location", "route": "location", "answer": "\n".join(lines), "locations": result,
            "sources": [{"title": "Official branch / ATM list", "section": "", "url": u, "page": None, "score": None}
                        for u in urls]}
