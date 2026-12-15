"""Intent classifier (TF-IDF + logistic regression) and reply logic."""
import json
import os
import re

import sklearn
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression

import db
import privacy

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
THRESHOLD = 0.55
FALLBACK = ("I am sorry, I did not understand that. You can ask me about deposits, loans, "
            "services, or branch and ATM locations, or visit your nearest branch for help.")
SECRET_WARNING = ("Please do not share your PIN, OTP, password or card number here. "
                  "Sonali Bank will never ask for them. If you shared them by mistake, "
                  "contact the bank helpline at once.")

with open(os.path.join(BASE_DIR, "data", "intents.json"), encoding="utf-8") as f:
    INTENTS = json.load(f)

_texts, _labels = [], []
for _name, _item in INTENTS.items():
    for _example in _item["examples"]:
        _texts.append(_example)
        _labels.append(_name)

def normalise(text):
    """Lowercase and turn simple plurals into singulars ("loans" -> "loan")."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return " ".join(w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in words)


vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, preprocessor=normalise)
# scikit-learn 1.10 renamed C to alpha (alpha = 1 / C); support both.
_sk_version = tuple(int(x) for x in sklearn.__version__.split(".")[:2])
_strength = {"alpha": 0.1} if _sk_version >= (1, 10) else {"C": 10}
model = LogisticRegression(max_iter=1000, **_strength).fit(vectorizer.fit_transform(_texts), _labels)

# Words that carry meaning (not "what", "is", "the"...). A question must share at
# least one of them with the training data, otherwise it is out of scope.
_KEYWORDS = {w for w in vectorizer.vocabulary_ if " " not in w and w not in ENGLISH_STOP_WORDS}
_analyzer = vectorizer.build_analyzer()


_EXAMPLES = {normalise(t) for t in _texts}


def _in_scope(text):
    if normalise(text) in _EXAMPLES:
        return True
    return any(token in _KEYWORDS for token in _analyzer(text))


def _location_answer(msg):
    lower = msg.lower()
    kind = "atm" if any(w in lower for w in ("atm", "booth", "cash", "withdraw")) else "branch"
    found = db.search(kind, msg)
    if found:
        lines = [f"{name}, {address}" for name, address, _, _ in found]
        return f"Here is what I found ({kind.upper() if kind == 'atm' else 'branch'}):\n- " + "\n- ".join(lines)
    return ("Please tell me the city or area (for example Dhaka, Gulshan, Chattogram or Bogura) "
            "and whether you need a branch or an ATM.")


def reply(message):
    msg = (message or "").strip()
    if not msg:
        return {"intent": "fallback", "confidence": 0.0, "answer": "Please type a question."}
    if privacy.mentions_secret(msg):
        return {"intent": "security", "confidence": 1.0, "answer": SECRET_WARNING}

    if not _in_scope(msg):
        return {"intent": "fallback", "confidence": 0.0, "answer": FALLBACK}

    probs = model.predict_proba(vectorizer.transform([msg]))[0]
    best = probs.argmax()
    intent, confidence = str(model.classes_[best]), float(probs[best])

    # "out_of_scope" is trained on unrelated questions (weather, flights...) so they
    # are recognised as such instead of being forced into a banking topic.
    if confidence < THRESHOLD or intent == "out_of_scope":
        return {"intent": "fallback", "confidence": round(confidence, 2), "answer": FALLBACK}
    answer = _location_answer(msg) if intent == "location" else INTENTS[intent]["response"]
    return {"intent": intent, "confidence": round(confidence, 2), "answer": answer}
