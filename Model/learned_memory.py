"""Shared learning memory: what SARA learned from earlier users helps every later user.

Two things are kept in storage/learned.db (SQLite, not in Git):
  answers  a good answer to a general question (so the same question, even worded a little
           differently or misspelled, is answered at once next time)
  aliases  "a question SARA did not understand" -> "the question the user then picked"
           (learned when a user clicks a "Did you mean ...?" button), so the next user who asks
           the unclear question gets the right answer directly.

Privacy: only general questions are kept. Anything with long numbers, e-mail addresses, urgent
fraud reports, small talk or refused questions is never stored, and nothing identifies a user.
"""
import json
import re
import sqlite3
import threading
import time
from contextlib import closing

import config

_lock = threading.Lock()
_rows = None            # in-memory copy: key -> (tokens, reply)
_aliases = None         # key -> question
MAX_ROWS = 5000
STORE_ROUTES = {"guide", "documents", "location", "web"}
FUZZY_MIN = 0.80        # token overlap (Jaccard) for "the same question in other words"


def _db():
    path = config.LEARNED_DB
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path), timeout=5)
    con.execute("CREATE TABLE IF NOT EXISTS answers (key TEXT PRIMARY KEY, reply TEXT NOT NULL, hits INTEGER "
                "DEFAULT 1, updated REAL)")
    con.execute("CREATE TABLE IF NOT EXISTS aliases (key TEXT PRIMARY KEY, question TEXT NOT NULL, hits INTEGER "
                "DEFAULT 1, updated REAL)")
    return con


def _key(question):
    from Model.keyword_search import normalise
    return " ".join(re.sub(r"[^\w\s]", " ", normalise(question)).split())


def _tokens(question):
    from Model.keyword_search import tokens
    return frozenset(tokens(question))


def private(question: str) -> bool:
    """True when a question may contain personal data and must not be stored."""
    return bool(re.search(r"\d{4,}|@|\b(my name is|i am [a-z]+ [a-z]+)\b", question or "", re.I)) or len(question) > 200


def _load():
    global _rows, _aliases
    if _rows is not None:
        return
    rows, aliases = {}, {}
    try:
        with closing(_db()) as con:
            for key, reply in con.execute("SELECT key, reply FROM answers ORDER BY updated DESC LIMIT ?", (MAX_ROWS,)):
                try:
                    rows[key] = (_tokens(key), json.loads(reply))
                except ValueError:
                    continue
            aliases = dict(con.execute("SELECT key, question FROM aliases"))
    except sqlite3.Error:
        pass
    _rows, _aliases = rows, aliases


def recall(question: str) -> dict | None:
    """A stored answer for this question (exact, or the same words in another order / spelling)."""
    if not config.LEARNING or private(question):
        return None
    with _lock:
        _load()
        key = _key(question)
        hit = _rows.get(key)
        if hit:
            return dict(hit[1])
        wanted = _tokens(question)
        if len(wanted) < 2:
            return None
        best, best_score = None, 0.0
        for tokens, reply in _rows.values():
            if not tokens:
                continue
            score = len(wanted & tokens) / len(wanted | tokens)
            if score > best_score:
                best, best_score = reply, score
        return dict(best) if best is not None and best_score >= FUZZY_MIN else None


def alias(question: str) -> str | None:
    """The question earlier users meant when they typed this one."""
    if not config.LEARNING:
        return None
    with _lock:
        _load()
        return _aliases.get(_key(question))


def remember(question: str, reply: dict) -> None:
    if (not config.LEARNING or private(question) or reply.get("status") not in ("answered", "location")
            or reply.get("route") not in STORE_ROUTES or reply.get("notice", "").startswith("This is my best guess")):
        return
    keep = {k: v for k, v in reply.items() if k not in ("latency_ms", "cached", "learned", "corrected")}
    _write("answers", _key(question), json.dumps(keep, ensure_ascii=False))
    with _lock:
        _load()
        _rows[_key(question)] = (_tokens(question), keep)


def learn_alias(unclear_question: str, chosen_question: str) -> None:
    """A user asked something unclear, then picked a suggestion: remember what they meant."""
    if not config.LEARNING or private(unclear_question) or _key(unclear_question) == _key(chosen_question):
        return
    _write("aliases", _key(unclear_question), chosen_question)
    with _lock:
        _load()
        _aliases[_key(unclear_question)] = chosen_question


def _write(table, key, value):
    column = "reply" if table == "answers" else "question"
    try:
        with _lock, closing(_db()) as con:
            con.execute(f"INSERT INTO {table} (key, {column}, hits, updated) VALUES (?, ?, 1, ?) "
                        f"ON CONFLICT(key) DO UPDATE SET {column}=excluded.{column}, hits=hits+1, updated=excluded.updated",
                        (key, value, time.time()))
            con.execute(f"DELETE FROM {table} WHERE key NOT IN (SELECT key FROM {table} ORDER BY updated DESC LIMIT ?)",
                        (MAX_ROWS,))
            con.commit()
    except sqlite3.Error:
        pass


def forget_all() -> None:
    """Clear the memory (tests, or when the documents change a lot)."""
    global _rows, _aliases
    with _lock:
        try:
            with closing(_db()) as con:
                con.execute("DELETE FROM answers")
                con.execute("DELETE FROM aliases")
                con.commit()
        except sqlite3.Error:
            pass
        _rows, _aliases = {}, {}
