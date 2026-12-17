"""Live lookup on the official website (www.sonalibank.com.bd) when the stored documents have no answer.

Safety rules:
- Only pages in OFFICIAL_PAGES are fetched (fixed list, https, one host). The user can never choose a URL.
- Short timeout and a size limit; redirects to other hosts are refused.
- The page text is only quoted (the best 2-3 sentences), never executed or rendered as HTML.
- Results are cached for WEB_CACHE_SECONDS; any failure simply returns None (offline still works).
"""
import re
import threading
import time
from urllib.parse import urlparse

import config

BASE = "https://www.sonalibank.com.bd/"
ALLOWED_HOST = "www.sonalibank.com.bd"
MAX_BYTES = 1_500_000
OFFICIAL_PAGES = {
    "mission.php": "mission vision slogan goal ভিশন মিশন",
    "chairman.php": "chairman chairperson board চেয়ারম্যান",
    "ceo.php": "managing director md ceo এমডি ব্যবস্থাপনা",
    "director.php": "director directors board",
    "profile.php": "profile swift capital employees company secretary registered incorporation",
    "overview.php": "overview history subsidiary subsidiaries nationalised established foreign",
    "SonaliMobileApps.php": "mobile apps app download",
    "SonaliePaymentGateway.php": "payment gateway spg online payment",
    "islami_banking_window_list.php": "islami islamic shariah window windows",
    "offshore_banking/index.php": "offshore",
    "credit-rating.php": "credit rating",
    "sonali_corporate_ibanking.php": "internet banking corporate ibanking",
    "binimoy.php": "binimoy",
    "passport_br.php": "passport fee fees",
    "list-of-exchange.php": "exchange house houses remittance foreign abroad",
    "representative.php": "representative office",
    "swift_branch.php": "swift branch branches",
    "ad_branch.php": "ad authorised authorized dealer",
    "overseas_branch.php": "overseas kolkata siliguri india",
    "card.php": "card cards visa debit credit prepaid",
    "locker.php": "locker",
    "sms-services.php": "sms alert push pull",
    "SonalieWallet.php": "ewallet e-wallet wallet",
    "SonalieSheba.php": "esheba e-sheba",
    "agentbanking/index.php": "agent banking outlet",
}
_cache: dict[str, tuple[float, str]] = {}
_lock = threading.Lock()


GENERIC = {"sonali", "bank", "banking", "service", "branch", "list", "how", "what", "account"}


def _wanted(question):
    from Model.keyword_search import tokens
    return set(tokens(question)) - GENERIC


def _pick_page(question: str) -> str | None:
    """The official page whose topic words match the question best (a clear match only)."""
    from Model.keyword_search import tokens
    wanted = _wanted(question)
    best, best_hits = None, 0
    for page, words in OFFICIAL_PAGES.items():
        hits = len(wanted & (set(tokens(words)) - GENERIC))
        if hits > best_hits:
            best, best_hits = page, hits
    # one topic word is enough only for a short question ("swift code", "locker")
    return best if best_hits >= 2 or (best_hits == 1 and len(wanted) <= 2) else None


def _fetch_text(page: str) -> str | None:
    with _lock:
        hit = _cache.get(page)
        if hit and time.time() - hit[0] < config.WEB_CACHE_SECONDS:
            return hit[1]
    import requests
    from bs4 import BeautifulSoup

    url = BASE + page
    try:
        response = requests.get(url, timeout=config.WEB_TIMEOUT_SECONDS, allow_redirects=True, stream=True,
                                headers={"User-Agent": "SonaliBankAssistant/1.0 (internship prototype)"})
        if urlparse(response.url).hostname != ALLOWED_HOST or response.status_code != 200:
            return None
        body = response.raw.read(MAX_BYTES, decode_content=True)
    except Exception:
        return None
    soup = BeautifulSoup(body, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "noscript", "form"]):
        tag.decompose()
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
    with _lock:
        _cache[page] = (time.time(), text)
    return text


def lookup(question: str) -> dict | None:
    """{"answer", "url", "title"} with a short quote from the best official page, or None."""
    if not config.WEB_LOOKUP:
        return None
    page = _pick_page(question)
    if not page:
        return None
    text = _fetch_text(page)
    if not text or len(text) < 150 or "404" in text[:60] or "Under Construction" in text[:200]:
        return None
    from Model.keyword_search import tokens
    wanted = _wanted(question)
    sentences = []
    for part in re.split(r"(?<=[.!?।])\s+", text):
        part = part.strip()
        while len(part) > 400:  # lists and tables have no full stops: cut them into readable pieces
            cut = part.rfind(" ", 0, 300) or 300
            sentences.append(part[:cut])
            part = part[cut:].strip()
        if len(part) >= 30:
            sentences.append(part)
    scored = sorted(((len(wanted & set(tokens(s))), i) for i, s in enumerate(sentences)), reverse=True)
    needed = 2 if len(wanted) >= 3 else 1
    chosen = sorted(i for score, i in scored[:3] if score >= needed)
    if not chosen:          # the page does not really answer it: better no answer than a wrong one
        return None
    quote = " ".join(sentences[i] for i in chosen)
    return {"answer": quote[:700], "url": BASE + page, "title": page.split("/")[0].replace(".php", "")}
