"""Answer cache: a repeated question is answered from memory instead of searching again.

Keyed on the language and the normalised question, so "What is e-Wallet?" and "what is e wallet"
share one entry. Thread-safe (Streamlit serves every visitor from one process), size-limited (LRU)
and time-limited, so updated documents show up after CACHE_TTL_SECONDS. Only general answers are
stored: no user data is ever kept, and follow-up questions that depend on a chat are not cached.
"""
import re
import threading
import time
from collections import OrderedDict

import config

_lock = threading.Lock()
_store: "OrderedDict[str, tuple[float, dict]]" = OrderedDict()
CACHEABLE = {"answered", "passages", "location", "no_information"}


def key(question: str, lang: str | None) -> str:
    from Model.keyword_search import normalise
    text = re.sub(r"[^\w\s]", " ", normalise(question))
    return f"{lang or 'auto'}|{' '.join(text.split())}"


def get(question: str, lang=None) -> dict | None:
    k = key(question, lang)
    with _lock:
        hit = _store.get(k)
        if not hit:
            return None
        stored, reply = hit
        if time.time() - stored > config.CACHE_TTL_SECONDS:
            _store.pop(k, None)
            return None
        _store.move_to_end(k)
        return dict(reply)


def put(question: str, lang, reply: dict) -> None:
    if reply.get("status") not in CACHEABLE or reply.get("route") == "emergency":
        return
    with _lock:
        _store[key(question, lang)] = (time.time(), dict(reply))
        _store.move_to_end(key(question, lang))
        while len(_store) > config.CACHE_MAX_ITEMS:
            _store.popitem(last=False)


def clear() -> None:
    with _lock:
        _store.clear()


def size() -> int:
    return len(_store)
