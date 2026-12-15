"""Masks personal data before a message is logged (report section 7)."""
import re

_PATTERNS = [
    (re.compile(r"\b\d{12,19}\b"), "[NUMBER]"),            # card / account numbers
    (re.compile(r"(\+?88)?01[3-9]\d{8}\b"), "[PHONE]"),     # Bangladeshi mobile numbers
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[EMAIL]"),
    (re.compile(r"\b\d{4,6}\b"), "[CODE]"),                 # PIN / OTP-like codes
]

SENSITIVE_WORDS = ("pin", "otp", "password", "cvv")


def mask(text):
    for pattern, label in _PATTERNS:
        text = pattern.sub(label, text)
    return text


def mentions_secret(text):
    lower = text.lower()
    return any(re.search(rf"\b{w}\b", lower) for w in SENSITIVE_WORDS) and bool(re.search(r"\d{4,}", text))
