"""The guide catalogue (step-by-step answers) and the official forms offered for download.

data/knowledge/guides.json  one entry per task: title, example questions, keywords, steps/bullets
                            (English and, where written, Bangla), forms, images, links, related guides
data/knowledge/forms.json   official PDF forms: id, title, file in Asset/forms/, official URL
"""
import json
from functools import lru_cache

import config


@lru_cache(maxsize=1)
def load_guides(path=None) -> list[dict]:
    guides = json.loads((path or config.GUIDES_FILE).read_text(encoding="utf-8"))
    ids = [g["id"] for g in guides]
    if len(ids) != len(set(ids)):
        raise ValueError("guides.json has duplicate ids")
    return guides


@lru_cache(maxsize=1)
def load_forms(path=None) -> dict:
    return {f["id"]: f for f in json.loads((path or config.FORMS_FILE).read_text(encoding="utf-8"))}


@lru_cache(maxsize=1)
def load_min_balance() -> list[dict]:
    """Minimum first deposit per account type (data/knowledge/min_balance.json, from the deposit page DEP-01)."""
    return json.loads((config.KNOWLEDGE_DIR / "min_balance.json").read_text(encoding="utf-8"))


def guide_by_id(guide_id):
    return next((g for g in load_guides() if g["id"] == guide_id), None)


def form_info(form_id) -> dict | None:
    """Form record with the local file path (None if the id is unknown)."""
    form = load_forms().get(form_id)
    if not form:
        return None
    return {**form, "path": str(config.FORMS_DIR / form["file"])}


def image_path(file_name) -> str:
    return str(config.IMAGES_DIR / file_name)


def vocabulary() -> list[str]:
    """Words used by the guides; helps the spelling corrector."""
    words = []
    for g in load_guides():
        words += g.get("questions", []) + g.get("keywords", []) + [g["title"]]
    return words
