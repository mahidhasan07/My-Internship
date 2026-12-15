"""Phase 6: the RAG backend.

    from Controller import answer_question
    reply = answer_question("What documents do I need for a personal loan?")

Returns a dict (the contract the Streamlit view uses):
    status     "answered" | "no_information" | "location" | "refused" | "clarify" | "invalid_input" | "error"
    answer     Markdown text to show the user
    sources    [{"title", "section", "url", "page", "score"}] (documents that support the answer)
    route      "documents" | "location" | "safety" | "small_talk"
    category   "deposit" | "loan" | "service" | None
    notice     optional caution shown under the answer (e.g. unverified figures)
    locations  the raw location search result (location route only)
    latency_ms time taken

The search, generate and location functions can be passed in, so tests can replace them.
"""
import re
import time

import config
from Controller import prompt_builder, router, safety

FALLBACK = (f"{prompt_builder.NO_INFO_PHRASE} {config.OFFICIAL_CONTACT}")
RATE_WORDS = r"\b(rate|rates|interest|fee|fees|charge|charges|commission|vat|profit)\b"


def _default_search(query):
    from Model.vector_store import search_chunks
    return search_chunks(query)


def _default_generate(system, user):
    from Model.llm import generate
    return generate(system, user)


def _default_locations(query):
    from Model.location_db import search_locations
    return search_locations(query)


def answer_question(question, history=None, *, search=None, generate=None, find_locations=None) -> dict:
    started = time.perf_counter()
    reply = _answer(question or "", history, search or _default_search, generate or _default_generate,
                    find_locations or _default_locations)
    reply.setdefault("sources", [])
    reply.setdefault("category", router.category(question or ""))
    reply["latency_ms"] = round((time.perf_counter() - started) * 1000, 1)
    return reply


def _answer(question, history, search, generate, find_locations) -> dict:
    blocked = safety.check(question)
    if blocked:
        return blocked
    question = question.strip()

    if router.route(question) == "location":
        return _location_answer(question, find_locations)

    # ---- 1. Retrieve -------------------------------------------------------------
    query = router.retrieval_query(question, history)
    try:
        chunks = search(query)
    except Exception as error:  # knowledge base missing or broken
        return {"status": "error", "route": "documents",
                "answer": "The knowledge base is not available right now, so I cannot answer safely.",
                "notice": str(error)}
    if not chunks:
        return {"status": "no_information", "route": "documents", "answer": FALLBACK}

    # ---- 2. Generate from the retrieved context only ---------------------------------
    context, used = prompt_builder.build_context(_unique(chunks))
    try:
        raw = generate(prompt_builder.SYSTEM_PROMPT, prompt_builder.build_user_prompt(question, context))
    except Exception as error:  # Ollama not running, model missing, timeout
        return {"status": "error", "route": "documents",
                "answer": "The language model is not available, so here are the most relevant passages "
                          "from the bank's documents:\n\n" + _passages_markdown(used[:2]),
                "sources": _sources(used[:2]), "notice": str(error)}

    # ---- 3. Check the answer ------------------------------------------------------------
    answer = _strip_no_info(raw or "")
    if len(answer) < 25:  # empty, or the model said only that it has no information
        return {"status": "no_information", "route": "documents", "answer": FALLBACK}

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
    reply = {"status": "answered", "route": "documents", "answer": answer, "sources": sources}
    if notices:
        reply["notice"] = " ".join(notices)
    return reply


# ------------------------------------------------------------------------------ helpers
_NO_INFO = re.compile(r"i (do not|don't) have (that|this|the) information[^.\n]*\.?(\s*\[\d+\])*", re.I)


def _strip_no_info(text):
    """Small models sometimes add the no-information sentence after a good answer: remove it."""
    return _NO_INFO.sub("", text).strip()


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


def _location_answer(question, find_locations):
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
                                           b.get("phone") or "") if x)
            lines.append(f"- **{b['branch_name'].title()}**, {b['address']} ({b['district']})"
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
