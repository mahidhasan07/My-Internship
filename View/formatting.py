"""Small display helpers for the chat view: call buttons, safe user text and the minimum balance cards.

Everything that comes from a user or a document is escaped before it is put into HTML.
"""
import html
import re

# Short codes that are real phone services; other short numbers (amounts, codes) are never made callable.
SHORT_CODES = {"16639": "Sonali Bank", "16236": "Bangladesh Bank", "999": "Emergency"}
_PHONE = re.compile(r"(?<![\d+])(\+?8809610016639|(?:\+?88)?01[3-9]\d{8}|0\d{1,2}-?\d{6,8}|16639|16236|999)(?![\d])")
_MARKDOWN = re.compile(r"([\\`*_{}\[\]()#+!|<>~])")


def phone_numbers(text: str, limit: int = 4) -> list[tuple[str, str]]:
    """[(label, tel_uri)] for the phone numbers in an answer, in order, without duplicates."""
    out, seen = [], set()
    for match in _PHONE.finditer(text or ""):
        number = match.group(1)
        if number == "999" and not re.search(r"\b(call|emergency|জরুরি|কল)\b", (text or "").lower()):
            continue
        digits = re.sub(r"[^\d+]", "", number)
        if digits in seen:
            continue
        seen.add(digits)
        label = f"{SHORT_CODES[digits]} {digits}" if digits in SHORT_CODES else number
        out.append((label, "tel:" + digits))
        if len(out) >= limit:
            break
    return out


def call_buttons_html(text: str, call_word: str = "Call") -> str:
    numbers = phone_numbers(text)
    if not numbers:
        return ""
    links = "".join(f"<a class='sb-call' href='{html.escape(uri)}'>📞 {html.escape(call_word)} "
                    f"{html.escape(label)}</a>" for label, uri in numbers)
    return f"<div class='sb-calls'>{links}</div>"


def plain(text: str) -> str:
    """User text shown as typed: no Markdown links, images or HTML."""
    return _MARKDOWN.sub(r"\\\1", text or "")


def min_balance_cards_html(rows: list[dict], bangla: bool = False) -> str:
    """Receipt-style cards (like the reference design): account name, the minimum amount, key facts."""
    cards = []
    for r in rows:
        facts = "".join(f"<div class='mb-row'><span>{html.escape(k)}</span><b>{html.escape(v)}</b></div>"
                        for k, v in r.get("rows", []))
        name = r.get("name_bn") if bangla and r.get("name_bn") else r["name"]
        question = (f"{name} খুলতে কত টাকা লাগে?" if bangla else f"How much do I need to open a {r['name']}?")
        cards.append(
            "<div class='mb-card'>"
            f"<div class='mb-top'><div class='mb-kicker'>{'উদাহরণ প্রশ্ন' if bangla else 'Example question'}</div>"
            f"<div class='mb-q'>{html.escape(question)}</div></div>"
            "<div class='mb-cut'></div>"
            f"<div class='mb-name'>{html.escape(name)}</div>"
            f"<div class='mb-row mb-main'><span>{html.escape(r['label'])}</span><b>{html.escape(r['amount'])}</b></div>"
            f"{facts}"
            "<div class='mb-src'>Source: Deposit Accounts, sonalibank.com.bd</div>"
            "</div>")
    return "<div class='mb-grid'>" + "".join(cards) + "</div>"


def speech_text(markdown: str, limit: int = 600) -> str:
    """Answer text for reading aloud: no Markdown symbols, links or emoji clutter."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", markdown or "")
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"^#+\s*|[*_`>|#]+", "", text, flags=re.M)
    text = re.sub(r"\|?-{3,}\|?", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]
