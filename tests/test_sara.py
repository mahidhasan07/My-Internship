"""Round 4 (SARA): shared learning memory, safe uploads, file answers, speed gate and view helpers."""
import io
import zipfile

import pytest

from Controller import answer_question, guide_matcher
from Controller.file_answers import answer_about_files
from Model import learned_memory
from Model.uploads import UploadRejected, read_upload
from View.client_extras import extras_html
from View.formatting import speech_text


def never(*_):
    raise AssertionError("must not be called")


@pytest.fixture(autouse=True)
def clean_memory():
    learned_memory.forget_all()
    yield
    learned_memory.forget_all()


# ---------------------------------------------------------------- learning memory
def test_good_answer_is_remembered_for_the_next_user():
    reply = {"status": "answered", "route": "guide", "guide_id": "chairman", "answer": "The chairman is ..."}
    learned_memory.remember("Who is the chairman of Sonali Bank?", reply)
    assert learned_memory.recall("who is the chairman of sonali bank")["guide_id"] == "chairman"
    assert learned_memory.recall("Sonali Bank chairman who is the") is not None        # same words, other order


def test_private_or_unclear_answers_are_not_remembered():
    good = {"status": "answered", "route": "guide", "answer": "x"}
    learned_memory.remember("my account 1234567 balance", good)
    learned_memory.remember("someone took money", {"status": "answered", "route": "emergency", "answer": "x"})
    learned_memory.remember("hi", {"status": "answered", "route": "small_talk", "answer": "x"})
    assert learned_memory.recall("my account 1234567 balance") is None
    assert learned_memory.recall("someone took money") is None


def test_suggestion_click_teaches_sara_what_users_mean():
    learned_memory.learn_alias("ewalet lockd help pls", "I forgot my e-wallet PIN")
    r = answer_question("ewalet lockd help pls", search=never, generate=never, cache=True, web=False)
    assert r["guide_id"] == "ewallet_pin_reset" and r["learned"] and r["corrected"] == "I forgot my e-wallet PIN"


def test_learned_from_is_stored_when_the_user_picks_a_suggestion():
    answer_question("How do I change my mobile number?", cache=True, web=False, learned_from="mobil numbr chng")
    assert learned_memory.alias("mobil numbr chng") == "How do I change my mobile number?"


# ---------------------------------------------------------------- speed and accuracy
def test_weak_document_match_does_not_call_the_slow_model():
    weak = [{"chunk_id": "x", "text": "T\nsomething", "title": "T", "section": "", "url": "", "page": 1,
             "score": 0.4, "rank_score": 0.45}]
    r = answer_question("what is the qcash product", search=lambda q: weak, generate=never, web=False)
    assert r["status"] in ("no_information", "answered")


def test_the_bank_name_does_not_make_a_guide_match():
    assert guide_matcher.best_guide("what is q cash of sonali bank") is None
    assert guide_matcher.best_guide("How do I send money to another bank?")["id"] == "ewallet_beftn"


def test_forgot_password_is_not_changed_to_passport():
    r = answer_question("i asked, if i forget my e wallet password then how can i log in?", search=never,
                        generate=never)
    assert r["guide_id"] == "ewallet_pin_reset"


def test_sara_introduces_itself():
    r = answer_question("who are you", search=never, generate=never)
    assert "SARA" in r["answer"]


# ---------------------------------------------------------------- uploads
def _png():
    from PIL import Image
    out = io.BytesIO()
    Image.new("RGB", (40, 30), "navy").save(out, format="PNG")
    return out.getvalue()


def _docx(text):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("word/document.xml", f"<w:document><w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body></w:document>")
    return out.getvalue()


def test_allowed_files_are_read():
    assert read_upload("photo.png", _png())["kind"] == "image"
    assert "fixed deposit" in read_upload("note.docx", _docx("The fixed deposit matures in March."))["text"]
    assert read_upload("a.txt", b"hello world")["text"] == "hello world"


@pytest.mark.parametrize("name, data", [("virus.exe", b"MZ..."), ("fake.pdf", b"MZ not a pdf"), ("fake.png", b"GIF89a"),
                                        ("big.txt", b"a" * (11 * 1024 * 1024)), ("empty.txt", b""),
                                        ("bin.txt", b"\x00\x01\x02binary")])
def test_unsafe_files_are_rejected(name, data):
    with pytest.raises(UploadRejected):
        read_upload(name, data)


def test_file_name_is_cleaned():
    assert read_upload("../../etc/<b>x</b>.txt", b"text here")["name"].count("/") == 0


def test_question_about_a_file_quotes_the_right_part():
    doc = read_upload("note.txt", b"Welcome letter. The fixed deposit matures on 1 March 2027. Call the branch for renewal.")
    r = answer_about_files("when does the deposit mature?", [doc])
    assert "1 March 2027" in r["answer"] and r["route"] == "files"


def test_picture_only_is_saved_with_an_honest_reply():
    r = answer_about_files("", [read_upload("p.png", _png())])
    assert "My files" in r["answer"]


# ---------------------------------------------------------------- view helpers
def test_extras_html_is_safe_and_has_the_features():
    page = extras_html("en", True)
    assert page.count("</script>") == 1 and "SpeechRecognition" in page and "sara-plant" in page and "sara-pet" in page
    assert "?logout=idle" in page and '"warn": 480' in page and '"logout": 600' in page



def test_voice_chat_and_typing_are_built_in():
    page = extras_html("bn", True, "Mahid", {"files": "My files"})
    assert "sara-vc" in page and "vcPoll" in page and "continuous = true" in page      # pop-up and live typing
    assert '"lang": "bn-BD"' in page and '"first": "Mahid"' in page
    for words in ("new chat", "switch to Bangla", "log out"):                               # voice commands hint
        assert words in page
    assert "getUserMedia" in page and "not-allowed" in page                                 # clear mic errors


def test_extras_name_cannot_break_out_of_the_script():
    page = extras_html("en", True, "</script><img src=x onerror=alert(1)>")
    assert page.count("</script>") == 1

def test_speech_text_has_no_markdown():
    assert speech_text("### Title\n1. **Call** [16639](tel:16639) now") == "Title 1. Call 16639 now"


# ---------------------------------------------------------------- card forms and guideline (Circular 232)
@pytest.mark.parametrize("question, guide_id", [
    ("What is the credit card cash withdrawal limit?", "credit_card_charges"),
    ("credit card annual fee", "credit_card_charges"),
    ("how do i pay my credit card bill", "credit_card_payment"),
    ("dollar endorsement", "credit_card_usd"),
    ("how to enable e-commerce on my credit card", "card_ecommerce"),
    ("ATM did not give money but my account was debited", "card_dispute"),
    ("increase my credit card limit", "credit_card_manage"),
    ("card division phone number", "card_contacts"),
    ("How do I block my debit card?", "debit_card_services"),
])
def test_card_questions_get_instant_answers(question, guide_id):
    r = answer_question(question, search=never, generate=never, web=False)
    assert r["status"] == "answered" and r["guide_id"] == guide_id


def test_every_form_file_exists_and_links_to_the_official_site():
    import json
    import config
    forms = json.loads((config.KNOWLEDGE_DIR / "forms.json").read_text(encoding="utf-8"))
    for f in forms:
        assert (config.FORMS_DIR / f["file"]).is_file(), f["file"]
        assert f["url"].startswith("https://www.sonalibank.com.bd/"), f["id"]
