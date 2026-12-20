"""Matches a question to a step-by-step guide, and builds "Did you mean ...?" suggestions.

score(question, guide) is 0..1:
    0.6 x best word overlap (F1) with the guide's example questions and title
  + 0.4 x keyword evidence (a two-word keyword counts more than a single word)
A score of config.GUIDE_MIN_SCORE or more shows the guide directly; config.SUGGEST_MIN_SCORE or more
offers it as a suggestion.
"""
import re

import config
from Model import guides as guide_store
from Model.keyword_search import normalise, tokens

WIDE_IMAGES = ("esheba_manual", "locker_", "branches_by")
SMALL_IMAGES = ("chairman", "md")          # portraits are shown small
BANGLA = re.compile(r"[ঀ-৿]")


def is_bangla(text: str) -> bool:
    return len(BANGLA.findall(text or "")) >= 2


def _f1(query, example):
    q, e = set(query), set(example)
    overlap = len(q & e)
    if not overlap:
        return 0.0
    precision, recall = overlap / len(q), overlap / len(e)
    return 2 * precision * recall / (precision + recall)


def _keyword_score(text_norm, query_tokens, keywords):
    """Keyword evidence. Spelling variants of one keyword ("e-wallet", "e wallet") count once."""
    score, seen = 0.0, set()
    for kw in keywords:
        kw_tokens = list(dict.fromkeys(tokens(kw)))
        key = frozenset(kw_tokens)
        if not kw_tokens or key in seen:
            continue
        if BANGLA.search(kw):
            hit = normalise(kw) in text_norm or all(t in text_norm for t in kw_tokens)
        else:
            hit = all(t in query_tokens for t in kw_tokens)
        if hit:
            seen.add(key)
            score += 0.5 if len(kw_tokens) > 1 else 0.3
    return min(score, 1.0)


# The bank's own name is in almost every question; it must not make an unrelated guide look like a match.
GENERIC = {"sonali", "plc", "sbl", "সোনালী"}
_BANK_NAME = re.compile(r"\bsonali\s+bank\w*(\s+plc)?\b|সোনালী\s*ব্যাংক\S*", re.I)


def _core_tokens(text):
    """Tokens without the bank's own name ("Sonali Bank"), or all tokens if nothing else is left."""
    words = tokens(_BANK_NAME.sub(" sonali ", text or ""))
    core = [w for w in words if w not in GENERIC]
    return core or words


def score(question: str, guide: dict) -> float:
    q_tokens = tokens(question)
    if not q_tokens:
        return 0.0
    q_core = _core_tokens(question)
    text_norm = normalise(question)
    examples = guide.get("questions", []) + [guide["title"], guide.get("title_bn", "")]
    overlap = max((_f1(q_core, _core_tokens(e)) for e in examples if e), default=0.0)
    return round(0.6 * overlap + 0.4 * _keyword_score(text_norm, set(q_core), guide.get("keywords", [])), 3)


def rank(question: str, guides=None, limit=5) -> list[tuple[float, dict]]:
    scored = [(score(question, g), g) for g in (guides or guide_store.load_guides())]
    scored = [x for x in scored if x[0] > 0]
    scored.sort(key=lambda x: -x[0])
    return scored[:limit]


# One-word questions are too broad to answer; offer the most useful tasks for the topic instead.
BROAD_TOPICS = {
    "account": ["open_account_branch", "esheba_open_account", "account_forms", "account_services"],
    "accounts": ["open_account_branch", "esheba_open_account", "account_forms", "account_services"],
    "card": ["debit_card_apply", "debit_card_services", "credit_card_apply"],
    "cards": ["debit_card_apply", "debit_card_services", "credit_card_apply"],
    "service": ["account_services", "ewallet_about", "esheba_services", "agent_banking"],
    "services": ["account_services", "ewallet_about", "esheba_services", "agent_banking"],
    "app": ["ewallet_about", "esheba_services", "esheba_open_account"],
    "help": ["open_account_branch", "ewallet_about", "account_services", "all_forms"],
    "bank": ["open_account_branch", "ewallet_about", "agent_banking", "all_forms"],
    "banking": ["ewallet_about", "agent_banking", "esheba_services"],
    "একাউন্ট": ["open_account_branch", "esheba_open_account", "account_forms"],
    "হিসাব": ["open_account_branch", "esheba_open_account", "account_forms"],
}


def topic_suggestions(question: str, bangla=False) -> list[str]:
    key = normalise(question).strip(" ?!.")
    return [_suggestion_text(g, bangla) for g in (guide_store.guide_by_id(i) for i in BROAD_TOPICS.get(key, [])) if g]


# Fact questions ("how many...", "what is the limit/rate...") go to the documents unless a guide fits very well.
FACT_QUESTION = re.compile(r"\b(how (many|much|long)|minimum|maximum|limit|rate|rates|interest|fee|fees|charge|charges|"
                           r"when|how old|eligib\w*|who can)\b|কত|কতগুলো|কখন|সর্বনিম্ন|সর্বোচ্চ|সীমা")
FACT_MIN_SCORE = 0.85


def best_guide(question: str, guides=None):
    ranked = rank(question, guides, limit=3)
    if not ranked:
        return None
    if FACT_QUESTION.search(normalise(question)):
        # "How much do I need to open an account?" -> a fact guide (minimum balance) beats a how-to guide
        for s, g in ranked:
            if g.get("fact") and s >= config.GUIDE_MIN_SCORE:
                return g
        return ranked[0][1] if ranked[0][0] >= FACT_MIN_SCORE else None
    return ranked[0][1] if ranked[0][0] >= config.GUIDE_MIN_SCORE else None


def suggestions(question: str, guides=None, limit=4, exclude=(), min_score=None, bangla=None) -> list[str]:
    """Example questions of the closest guides, for "Did you mean ...?" buttons."""
    bangla = is_bangla(question) if bangla is None else bangla
    min_score = config.SUGGEST_MIN_SCORE if min_score is None else min_score
    out = []
    for s, g in rank(question, guides, limit=limit + len(exclude)):
        if s < min_score or g["id"] in exclude:
            continue
        out.append(_suggestion_text(g, bangla))
    return out[:limit]


def related_suggestions(guide: dict, bangla=False, limit=3) -> list[str]:
    out = []
    for gid in guide.get("related", [])[:limit]:
        g = guide_store.guide_by_id(gid)
        if g:
            out.append(_suggestion_text(g, bangla))
    return out


def _suggestion_text(guide, bangla):
    if bangla:
        bn = [q for q in guide.get("questions", []) if is_bangla(q)]
        if bn:
            return bn[0]
    return guide["questions"][0] if guide.get("questions") else guide["title"]


_ACCOUNT_WORDS = {"savings": ("saving", "savings", "সঞ্চয়ী"), "current": ("current", "চলতি"), "snd": ("snd", "notice"),
                  "daily_profit": ("daily", "profit"), "school": ("school", "student", "স্কুল"),
                  "rd": ("dps", "rd", "recurring", "monthly"), "fdr": ("fdr", "fixed"), "pfc": ("foreign", "dollar", "usd")}


def _min_balance_lines(question, bangla):
    rows = guide_store.load_min_balance()
    text = (question or "").lower()
    asked = [r for r in rows if any(w in text for w in _ACCOUNT_WORDS.get(r["id"], ()))]
    lines = [f"**{(r['name_bn'] if bangla else r['name'])}: {r['amount']}** ({r['label'].lower()})" for r in asked]
    header = "| হিসাব | সর্বনিম্ন |\n|---|---|" if bangla else "| Account | Minimum |\n|---|---|"
    table = "\n".join(f"| {r['name_bn'] if bangla else r['name']} | {r['amount']} |" for r in rows)
    return lines + [header + "\n" + table]


def render(guide: dict, question: str = "", bangla=None) -> dict:
    """Turn a guide into the reply contract (answer markdown + forms, images, links, suggestions).
    bangla: None = decide from the question; True/False = the language the user picked."""
    bangla = is_bangla(question) if bangla is None else bangla
    pick = (lambda key: guide.get(f"{key}_bn") or guide.get(key)) if bangla else guide.get
    lines = [f"### {pick('title')}"]
    if pick("intro"):
        lines.append(pick("intro"))
    if guide.get("cards") == "min_balance":
        lines.extend(_min_balance_lines(question, bangla))
    if pick("steps"):
        lines.append("\n".join(f"{i}. {step}" for i, step in enumerate(pick("steps"), start=1)))
    if pick("bullets"):
        lines.append("\n".join(f"- {b}" for b in pick("bullets")))
    if guide.get("note"):
        lines.append(f"💡 {guide['note']}")
    forms = [f for f in (guide_store.form_info(fid) for fid in guide.get("forms", [])) if f]
    if forms:
        lines.append("📄 " + ("নিচ থেকে ফরম ডাউনলোড করুন।" if bangla else "Download the form below."))
    # Phone screenshots are shown side by side; document pages and lists ("wide") full width on request.
    images = [{"file": guide_store.image_path(name), "caption": caption, "wide": name.startswith(WIDE_IMAGES),
               "small": name.startswith(SMALL_IMAGES)}
              for name, caption in guide.get("images", [])]
    links = [{"label": label, "url": url} for label, url in guide.get("links", [])]
    return {"status": "answered", "route": "guide", "guide_id": guide["id"], "answer": "\n\n".join(lines),
            "forms": forms, "images": images, "links": links, "cards": guide.get("cards"),
            "suggestions": related_suggestions(guide, bangla)}
