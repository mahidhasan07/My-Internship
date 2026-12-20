"""Quick internet answer for general questions SARA has no information about.

Google's Custom Search JSON API no longer accepts new customers (since 20 Jan 2026) and is switched off on
1 Jan 2027, so SARA uses public search APIs instead, in this order:

    1. Brave Search API        only when BRAVE_API_KEY is set
    2. DuckDuckGo Instant Answer API (no key)
    3. Wikipedia (English or Bangla, no key)

Safety and privacy rules:
- Fixed https hosts only; the user can never choose a URL. Redirects are not followed.
- Questions that hold personal data (long digit runs, emails, phone numbers, PIN/OTP words) are never sent out.
- Short timeout, size limit, HTML removed, text cleaned of injection attempts before it is shown.
- The reply is at most two sentences, and is always marked as coming from the internet, not from Sonali Bank.
- Results are cached; any failure returns None (the chatbot then answers politely without the internet).
"""
import html
import re
import threading
import time
from urllib.parse import quote

import config

HOSTS = {"api.search.brave.com", "api.duckduckgo.com", "en.wikipedia.org", "bn.wikipedia.org"}
MAX_BYTES = 400_000
MAX_CHARS = 300
USER_AGENT = "SARA-internship-prototype/1.0 (educational chatbot)"

_cache: dict[tuple[str, str], tuple[float, dict | None]] = {}
_lock = threading.Lock()

_PRIVATE = re.compile(r"\d{6,}|\d[\d -]{9,}\d|[\w.+-]+@[\w-]+\.[\w.]+|\b(pin|otp|password|passcode|cvv|cvc|"
                      r"account number|a/c no)\b|পিন|ওটিপি|পাসওয়ার্ড", re.I)
_FILLER = re.compile(r"^(please |pls |can you |could you |tell me |do you know |i want to know |search |google )+"
                     r"|\b(on (the )?(internet|google|web)|from (the )?(internet|google|web))\b|[?!.]+$", re.I)


def is_private(question: str) -> bool:
    return bool(_PRIVATE.search(question or ""))


def search_query(question: str) -> str:
    """The words worth searching for ("please tell me who is the president of usa?" -> "who is the president of usa")."""
    q = re.sub(r"\s+", " ", question or "").strip()
    for _ in range(3):
        q = _FILLER.sub("", q).strip()
    return q[:120]


def short(text: str, limit: int = MAX_CHARS) -> str:
    """Clean text and keep the first one or two sentences, under `limit` characters."""
    from Controller.guard import clean_external
    text = clean_external(html.unescape(re.sub(r"<[^>]+>", " ", text or "")))
    text = re.sub(r"\s*\([^()]{0,80}\)", "", text)             # drop "(born 1946)", pronunciations
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?।])\s+", text)
    out = ""
    for s in sentences[:2]:
        if out and len(out) + len(s) + 1 > limit:
            break
        out = (out + " " + s).strip()
    if len(out) > limit:
        out = out[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return out


def _get_json(url, headers=None, params=None):
    import requests
    from urllib.parse import urlparse
    if urlparse(url).scheme != "https" or urlparse(url).hostname not in HOSTS:
        return None
    response = requests.get(url, params=params, timeout=config.INTERNET_TIMEOUT_SECONDS, allow_redirects=False,
                            headers={"User-Agent": USER_AGENT, "Accept": "application/json", **(headers or {})},
                            stream=True)
    if response.status_code != 200:
        return None
    body = response.raw.read(MAX_BYTES + 1, decode_content=True)
    if len(body) > MAX_BYTES:
        return None
    import json
    return json.loads(body.decode("utf-8", "replace"))


def _brave(query, lang):
    if not config.BRAVE_API_KEY:
        return None
    data = _get_json("https://api.search.brave.com/res/v1/web/search",
                     headers={"X-Subscription-Token": config.BRAVE_API_KEY},
                     params={"q": query, "count": 3, "safesearch": "strict", "text_decorations": 0})
    for item in ((data or {}).get("web") or {}).get("results", [])[:3]:
        text = short(item.get("description", ""))
        if len(text) >= 30:
            return {"answer": text, "title": short(item.get("title", ""), 90), "url": item.get("url", ""),
                    "provider": "Brave Search"}
    return None


_QUESTION_WORDS = re.compile(r"^(what|who|where|when|which)\s+(is|are|was|were)\s+(an?\s+|the\s+)?|^(define|meaning of|"
                             r"what does)\s+|\s+(mean|means)$", re.I)


def _duckduckgo(query, lang):
    data = _get_json("https://api.duckduckgo.com/",
                     params={"q": _QUESTION_WORDS.sub("", query).strip() or query, "format": "json", "no_html": 1, "skip_disambig": 1, "no_redirect": 1})
    if not data:
        return None
    text = data.get("Answer") if isinstance(data.get("Answer"), str) else ""
    text = text or data.get("AbstractText") or data.get("Definition") or ""
    text = short(text)
    if len(text) < 2:
        return None
    url = data.get("AbstractURL") or data.get("DefinitionURL") or ""
    return {"answer": text, "title": short(data.get("Heading", "") or query, 90), "url": url,
            "provider": data.get("AbstractSource") or "DuckDuckGo"}


def _wikipedia(query, lang):
    host = "bn.wikipedia.org" if lang == "bn" else "en.wikipedia.org"
    found = _get_json(f"https://{host}/w/api.php", params={"action": "query", "list": "search", "srsearch": query,
                                                           "format": "json", "srlimit": 1, "srprop": ""})
    hits = ((found or {}).get("query") or {}).get("search") or []
    if not hits:
        return None
    title = hits[0].get("title", "")
    page = _get_json(f"https://{host}/api/rest_v1/page/summary/" + quote(title.replace(" ", "_"), safe=""))
    if not page or page.get("type") == "disambiguation":
        return None
    text = short(page.get("extract", ""))
    if len(text) < 30:
        return None
    url = ((page.get("content_urls") or {}).get("desktop") or {}).get("page") or f"https://{host}/wiki/{quote(title)}"
    return {"answer": text, "title": title, "url": url, "provider": "Wikipedia"}


PROVIDERS = (_brave, _duckduckgo, _wikipedia)


def search(question: str, lang: str = "en") -> dict | None:
    """{"answer", "title", "url", "provider"} or None. Never raises."""
    if not config.INTERNET_SEARCH or is_private(question):
        return None
    query = search_query(question)
    if len(re.findall(r"\w{2,}", query)) < 2 and not re.search(r"[\u0980-\u09ff]{2,}", query):
        return None
    key = (query.lower(), lang)
    with _lock:
        hit = _cache.get(key)
        if hit and time.time() - hit[0] < config.INTERNET_CACHE_SECONDS:
            return hit[1]
    result = None
    deadline = time.time() + config.INTERNET_TIMEOUT_SECONDS * 2     # a quick reply, never a long wait
    for provider in PROVIDERS:
        if time.time() > deadline:
            break
        try:
            result = provider(query, lang)
        except Exception:      # offline, blocked, bad JSON: try the next provider
            result = None
        if result:
            break
    with _lock:
        if len(_cache) > 300:
            _cache.clear()
        _cache[key] = (time.time(), result)
    return result
