"""Guides, forms, images, suggestions, spelling, hybrid search, LLM providers and chat sessions."""
import json

import pytest

import config
from Controller import answer_question, guide_matcher
from Model import guides, llm
from Model.document_processor import extract_markdown
from Model.keyword_search import KeywordIndex, tokens
from Model.retriever import hybrid_search
from View import chat_state


def no_search(_):
    return []


def never(*_):
    raise AssertionError("must not be called")


# ---------------------------------------------------------------- catalogue integrity
def test_every_guide_points_to_existing_forms_images_and_guides():
    ids = {g["id"] for g in guides.load_guides()}
    forms = guides.load_forms()
    for g in guides.load_guides():
        assert g["questions"] and g["title"], g["id"]
        assert g.get("steps") or g.get("bullets") or g.get("intro"), g["id"]
        for fid in g.get("forms", []):
            assert fid in forms, (g["id"], fid)
        for name, _ in g.get("images", []):
            assert (config.IMAGES_DIR / name).exists(), name
        for rid in g.get("related", []):
            assert rid in ids, (g["id"], rid)


def test_every_form_file_exists_and_links_to_the_official_site():
    for form in guides.load_forms().values():
        assert (config.FORMS_DIR / form["file"]).stat().st_size > 1000, form["file"]
        assert form["url"].startswith("https://www.sonalibank.com.bd/")


def test_each_guide_matches_its_own_first_question():
    for g in guides.load_guides():
        assert guide_matcher.rank(g["questions"][0])[0][1]["id"] == g["id"], g["id"]


# ---------------------------------------------------------------- guide answers
@pytest.mark.parametrize("question, guide_id", [
    ("How do I change my mobile number?", "update_mobile"),
    ("I lost my cheque book", "cheque_book"),
    ("how to open acount online", "esheba_open_account"),        # typo is corrected first
    ("forgot e-wallet pin", "ewallet_pin_reset"),
    ("debit card lost", "debit_card_services"),
    ("How can I pay my DESCO bill?", "pay_bills"),
    ("ই-সেবা দিয়ে একাউন্ট খুলব কিভাবে", "esheba_open_account"),
    ("এজেন্ট ব্যাংকিং কি", "agent_banking"),
    ("Give me the forms", "all_forms"),
])
def test_how_to_questions_get_the_right_guide_without_retrieval(question, guide_id):
    r = answer_question(question, search=never, generate=never)
    assert r["route"] == "guide" and r["guide_id"] == guide_id
    assert r["answer"].startswith("### ") and r["sources"]


def test_guide_reply_has_steps_forms_images_and_related_questions():
    r = answer_question("How do I open an account online?", search=never, generate=never)
    assert "1. " in r["answer"] and "10. " in r["answer"]
    assert r["forms"][0]["id"] == "esheba_manual" and r["forms"][0]["path"].endswith(".pdf")
    assert len(r["images"]) >= 2 and all(i["file"].endswith(".jpg") for i in r["images"])
    assert r["suggestions"]


def test_bangla_question_gets_bangla_steps():
    r = answer_question("মোবাইল নম্বর পরিবর্তন করব কিভাবে", search=never, generate=never)
    assert r["guide_id"] == "update_mobile" and "গ্রাহক সেবা আবেদন ফরম" in r["answer"]
    assert {f["id"] for f in r["forms"]} == {"csa_en", "csa_bn"}


def test_fact_questions_go_to_the_documents_not_a_guide():
    calls = []
    answer_question("What is the interest rate of the Sonali Deposit Scheme?", search=lambda q: calls.append(q) or [],
                    generate=never)
    assert calls
    assert guide_matcher.best_guide("ই-সেবা অ্যাপ দিয়ে কত একাউন্ট খোলা হয়েছে?") is None


def test_unknown_question_offers_did_you_mean_suggestions():
    r = answer_question("open fixed deposit scheme account paperwork", search=no_search, generate=never)
    assert r["status"] in ("answered", "no_information")
    r = answer_question("can i pay bils with the app", search=no_search, generate=never)
    assert r["status"] == "answered" or r["suggestions"]


def test_no_information_with_suggestions_asks_did_you_mean():
    # ("card thing" alone now gets the card overview guide as a best guess)
    r = answer_question("card thing xyz", search=no_search, generate=never)
    assert r["status"] == "no_information" and "Did you mean" in r["answer"] and r["suggestions"]


def test_close_question_gets_the_best_guess_guide():
    r = answer_question("cheque problem help me", search=no_search, generate=never)
    assert r["status"] == "answered" and r["guide_id"] == "cheque_book" and "best guess" in r["notice"]


def test_broad_word_offers_topic_buttons():
    r = answer_question("account", search=never, generate=never)
    assert r["status"] == "clarify" and "How do I open a savings account?" in r["suggestions"]


def test_guides_can_be_switched_off():
    r = answer_question("How do I change my mobile number?", search=no_search, generate=never, guides=[])
    assert r["route"] == "documents" and r["suggestions"] == []


def test_passages_need_a_clear_match_when_no_model_is_available():
    weak = [{"chunk_id": "x", "text": "T\nsomething", "title": "T", "section": "", "url": "", "page": 1, "score": 0.31}]
    r = answer_question("what is the deposit weather today", search=lambda _: weak,
                        generate=lambda *a: (_ for _ in ()).throw(llm.LLMUnavailable("off")))
    assert r["status"] == "no_information"


# ---------------------------------------------------------------- keyword search, spelling, hybrid
CHUNKS = [
    {"chunk_id": "a", "text": "Sonali eSheba\nPay DESCO, DPDC and WASA bills", "title": "eSheba"},
    {"chunk_id": "b", "text": "Savings Account\nMinimum deposit BDT 1,000 for a savings account", "title": "Deposit"},
    {"chunk_id": "c", "text": "এজেন্ট ব্যাংকিং\nসপ্তাহে ০৭ দিন সকাল ০৮.০০ থেকে রাত ০৮.০০ পর্যন্ত নগদ জমা/উত্তোলন", "title": "Agent"},
]


def test_keyword_search_finds_exact_terms_and_bangla():
    index = KeywordIndex(CHUNKS)
    assert index.search("DESCO bill")[0]["chunk_id"] == "a"
    assert index.search("এজেন্ট ব্যাংকিং নগদ জমা")[0]["chunk_id"] == "c"
    assert index.search("weather forecast") == []


def test_spelling_correction_uses_document_words():
    index = KeywordIndex(CHUNKS, ["cheque book"])
    assert index.correct("minimum deposite for savngs acount") == "minimum deposit for savings account"
    assert index.correct("ATM in Sylhet") == "ATM in Sylhet"                # short / unknown words untouched


def test_tokens_merge_app_name_spellings():
    assert "ewallet" in tokens("Sonali e-Wallet") and "ewallet" in tokens("e wallet")
    assert "esheba" in tokens("Sonali e-Sheba") and "esheba" in tokens("eSheba")


def test_hybrid_search_promotes_chunks_found_by_both():
    vector = [{"chunk_id": "x", "score": 0.40, "text": ""}, {"chunk_id": "b", "score": 0.38, "text": ""}]
    keyword = [{"chunk_id": "b", "score": 1.0, "text": ""}, {"chunk_id": "a", "score": 0.6, "text": ""}]
    ranked = hybrid_search("q", top_k=3, vector_search=lambda q: vector, keyword_search=lambda q, k: keyword)
    assert [h["chunk_id"] for h in ranked] == ["b", "x", "a"]


def test_markdown_sections_become_blocks():
    blocks = extract_markdown("# Title\n\n## First\nline 1\nline 2\n## Second\nline 3\n")
    assert blocks == [{"section": "First", "text": "line 1\nline 2"}, {"section": "Second", "text": "line 3"}]


# ---------------------------------------------------------------- language model providers
class FakeResponse:
    def __init__(self, status, body):
        self.status_code, self._body, self.text = status, body, json.dumps(body)

    def json(self):
        return self._body


def test_api_provider_is_used_when_a_key_is_set(monkeypatch):
    import requests

    sent = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        sent.update(url=url, headers=headers, body=json)
        return FakeResponse(200, {"choices": [{"message": {"content": " Answer [1] "}}]})

    monkeypatch.setattr(config, "LLM_PROVIDER", "auto")
    monkeypatch.setattr(config, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(requests, "post", fake_post)
    assert llm.provider() == "api"
    assert llm.generate("sys", "user") == "Answer [1]"
    assert sent["url"].endswith("/chat/completions") and sent["headers"]["Authorization"] == "Bearer test-key"
    assert sent["body"]["messages"][0] == {"role": "system", "content": "sys"}


def test_api_errors_become_llm_unavailable(monkeypatch):
    import requests

    monkeypatch.setattr(config, "LLM_PROVIDER", "api")
    monkeypatch.setattr(config, "LLM_API_KEY", "bad")
    monkeypatch.setattr(requests, "post", lambda *a, **k: FakeResponse(401, {"error": "no"}))
    with pytest.raises(llm.LLMUnavailable, match="API key"):
        llm.generate("s", "u")


def test_provider_none_and_default(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "none")
    with pytest.raises(llm.LLMUnavailable):
        llm.generate("s", "u")
    assert llm.status()["provider"] == "none"
    monkeypatch.setattr(config, "LLM_PROVIDER", "auto")
    monkeypatch.setattr(config, "LLM_API_KEY", "")
    assert llm.provider() == "ollama"


# ---------------------------------------------------------------- chat sessions
def test_chat_sessions_like_chatgpt():
    state = {}
    chat_state.ensure(state)
    first = state["current_chat"]
    assert chat_state.new_chat(state) == first                      # an empty chat is reused
    chat_state.add_message(state, "user", "How do I open an account online with my NID card today?")
    chat_state.add_message(state, "assistant", "Steps...", {"status": "answered"})
    assert chat_state.current(state)["title"].endswith("…") and len(chat_state.current(state)["title"]) <= 38
    second = chat_state.new_chat(state)
    assert second != first and chat_state.current(state)["messages"] == []
    chat_state.add_message(state, "user", "ATM in Sylhet")
    assert [cid for cid, _ in chat_state.list_chats(state)] == [second, first]
    chat_state.switch(state, first)
    assert chat_state.history(state, 2)[0]["content"].startswith("How do I open")
    chat_state.delete(state, first)
    assert first not in state["chats"] and state["current_chat"] == second
