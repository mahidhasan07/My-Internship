import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

import main
import privacy

client = TestClient(main.app)


@pytest.mark.parametrize("question,intent", [
    ("hello", "greeting"),
    ("How do I open a savings account?", "deposit"),
    ("what is DPS", "deposit"),
    ("I want a home loan", "loan"),
    ("what documents do I need for a loan", "loan"),
    ("I lost my debit card", "service"),
    ("how to pay my electricity bill", "service"),
    ("ATM in Gulshan", "location"),
    ("is there a branch in Bogura", "location"),
])
def test_intents(question, intent):
    r = client.post("/chat", json={"message": question})
    assert r.status_code == 200
    assert r.json()["intent"] == intent


def test_location_lookup_returns_address():
    answer = client.post("/chat", json={"message": "ATM in Gulshan"}).json()["answer"]
    assert "Gulshan ATM" in answer


@pytest.mark.parametrize("question", [
    "what is the weather on mars tomorrow", "can you book me a flight", "tell me about mars", "who won the football game",
])
def test_unknown_question_falls_back(question):
    r = client.post("/chat", json={"message": question}).json()
    assert r["intent"] == "fallback"


def test_secret_is_never_accepted():
    r = client.post("/chat", json={"message": "my pin is 4821 please check"}).json()
    assert r["intent"] == "security"


def test_masking():
    masked = privacy.mask("call 01712345678 card 4111111111111111 otp 123456")
    assert "01712345678" not in masked and "4111111111111111" not in masked and "123456" not in masked


def test_too_long_message_rejected():
    assert client.post("/chat", json={"message": "a" * 501}).status_code == 422


def test_health():
    assert client.get("/health").json()["status"] == "ok"
