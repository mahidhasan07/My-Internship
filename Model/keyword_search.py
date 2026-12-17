"""Keyword (BM25) search over the same chunks as ChromaDB, plus spelling correction.

The default embedding model (all-MiniLM-L6-v2) only understands English, so Bangla questions and
exact terms (BEFTN, DPDC, locker...) are also matched by keywords. Results are merged with the
vector search in Model.retriever.
"""
import difflib
import math
import re
from collections import Counter

import config

_TOKEN = re.compile(r"[a-z0-9]+|[ঀ-৿]+")
STOPWORDS = set("""a an the is are was were be been am do does did i me my we our you your it its this that these those to of
in on at for from by with and or but if then so can could should would will shall may might how what which who whom whose
when where why please tell about give get want need know any some there their them they he she his her not no yes also
just only than too very much many more most one all each other such own same into out up down over under again""".split())
_ALIASES = [(r"\be[\s-]?wallet\b", "ewallet"), (r"\be[\s-]?sheba\b|\be[\s-]?seba\b|\be[\s-]?sheva\b", "esheba"),
            (r"ই-ওয়ালেট|ই ওয়ালেট", "ইওয়ালেট"), (r"ওটিপি", "otp"), (r"ই-সেবা|ই সেবা", "ইসেবা"), (r"\batm\b", "atm"), (r"\bcheck ?book\b", "cheque book")]


def normalise(text: str) -> str:
    text = (text or "").lower()
    for pattern, replacement in _ALIASES:
        text = re.sub(pattern, replacement, text)
    return text


_english = None


def english_words() -> set:
    """Common English words (data/knowledge/english_words.txt, from the MIT-licensed pyspellchecker
    frequency list). A real English word is never "corrected" ("password" must not become "passport")."""
    global _english
    if _english is None:
        try:
            path = config.KNOWLEDGE_DIR / "english_words.txt"
            _english = set(path.read_text(encoding="utf-8").split())
        except OSError:
            _english = set()
    return _english


def _stem(token: str) -> str:
    if token.isascii() and len(token) > 4:
        for suffix in ("ing", "es", "s"):
            if token.endswith(suffix) and len(token) - len(suffix) >= 3:
                return token[: -len(suffix)]
    return token


def tokens(text: str, keep_stopwords=False) -> list[str]:
    words = _TOKEN.findall(normalise(text))
    return [_stem(w) for w in words if keep_stopwords or w not in STOPWORDS]


# Frequent misspellings and Banglish words (Bangla written in English letters) -> what they mean.
COMMON_FIXES = {
    "acc": "account", "a/c": "account", "acnt": "account", "accnt": "account", "accunt": "account",
    "acount": "account", "akount": "account", "ekaunt": "account", "lon": "loan", "lone": "loan",
    "brunch": "branch", "brach": "branch", "branc": "branch", "bransh": "branch", "shakha": "branch",
    "chairmen": "chairman", "cheirman": "chairman", "minimun": "minimum", "minimam": "minimum",
    "balence": "balance", "ballance": "balance", "deposite": "deposit", "diposit": "deposit",
    "vission": "vision", "visson": "vision", "mision": "mission", "misson": "mission",
    "kivabe": "how", "kibhabe": "how", "kemne": "how", "khulbo": "open", "khulte": "open", "khola": "open",
    "lagbe": "need", "koto": "how much", "kothay": "where", "kotay": "where", "kache": "near",
    "closet": "closest", "clossest": "closest", "nearist": "nearest", "forgt": "forgot", "pasword": "password",
    "pasword": "password", "pasward": "password", "mobil": "mobile", "nombor": "number",
    "hw": "how", "opn": "open", "bnk": "bank", "wat": "what", "wht": "what", "whr": "where", "te": "the",
    "chq": "cheque", "cheq": "cheque", "plz": "please", "pls": "please",
}


# Everyday words that must never be "corrected" into document words ("live" -> "lives").
KEEP = set("""live lives living stay home house near nearest closest close stuck next hack hacked hacker took took
stole stolen someone money help hello thanks thank joke good fine okay sure what which where when mission vision
chairman director chief team step steps after then cannot working work problem please also today""".split())


class KeywordIndex:
    """Plain BM25 (k1=1.5, b=0.75); small enough to build at start-up."""

    def __init__(self, chunks, extra_vocabulary=()):
        self.chunks = list(chunks)
        self.docs = [tokens(c["text"]) for c in self.chunks]
        self.lengths = [len(d) for d in self.docs]
        self.avg = (sum(self.lengths) / len(self.docs)) if self.docs else 1
        self.freqs = [Counter(d) for d in self.docs]
        df = Counter(t for d in self.docs for t in set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        # Spelling uses the words as written (not stemmed), from the documents and the guides.
        raw = [w for c in self.chunks for w in _TOKEN.findall(normalise(c["text"]))]
        raw += [w for phrase in extra_vocabulary for w in _TOKEN.findall(normalise(phrase))]
        self.vocabulary = {w for w in raw if w.isascii() and w.isalpha() and len(w) >= 3}

    def correct(self, text: str) -> str:
        """Fix obvious typos ("acount", "chequebok") using words from the documents and guides."""
        out = []
        for word in re.findall(r"\S+", text):
            bare = re.sub(r"[^\w/-]", "", word.lower())
            if bare in COMMON_FIXES:
                out.append(COMMON_FIXES[bare])
                continue
            bare = bare.replace("/", "")
            if (bare.isascii() and bare.isalpha() and len(bare) >= 4 and bare not in STOPWORDS and bare not in KEEP
                    and bare not in english_words()
                    and bare not in self.vocabulary):
                match = difflib.get_close_matches(bare, self.vocabulary, n=1, cutoff=0.8 if len(bare) < 7 else 0.75)
                if match:
                    word = word.lower().replace(bare, match[0])
            out.append(word)
        return " ".join(out)

    def search(self, question: str, top_k=None) -> list[dict]:
        query = tokens(question)
        if not query or not self.docs:
            return []
        scored = []
        for i, freq in enumerate(self.freqs):
            score = 0.0
            for t in query:
                f = freq.get(t)
                if f:
                    score += self.idf[t] * f * 2.5 / (f + 1.5 * (1 - 0.75 + 0.75 * self.lengths[i] / self.avg))
            if score > 0:
                scored.append((score, i))
        scored.sort(reverse=True)
        best = scored[0][0] if scored else 1
        hits = []
        for score, i in scored[: top_k or config.TOP_K]:
            # Relative score (0..1); the best match must also cover a fair share of the query words.
            covered = sum(1 for t in set(query) if t in self.freqs[i]) / len(set(query))
            hits.append({**self.chunks[i], "score": round(min(score / best, 1.0) * covered, 3), "match": "keyword"})
        return [h for h in hits if h["score"] >= 0.34]


_index = None


def get_index():
    """Index of data/processed/chunks.json plus the guide vocabulary (built once)."""
    global _index
    if _index is None:
        from Model.document_processor import load_chunks
        from Model.guides import vocabulary

        _index = KeywordIndex(load_chunks(), vocabulary())
    return _index
