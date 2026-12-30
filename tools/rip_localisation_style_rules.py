"""Shared rules for scoring and reviewing EU4 localisation."""
import json
from pathlib import Path
import re

GLOSSARY_PATH = Path(__file__).with_name("data") / "localisation_style_glossary.json"
GLOSSARY = json.loads(GLOSSARY_PATH.read_text(encoding="utf-8"))

ROLE_GUIDANCE = {
    "title": "Збережи офіційні назви, власні імена й історичні титули. Назва має лишатися короткою.",
    "tooltip": "Пиши однозначно. Збережи всі умови, квантори, логічні «і»/«або», види володіння, пороги, ціну й тривалість. Переліки можуть мати крапки з комою.",
    "description": "Збережи голос оповідача, географію, час, причини та ігрові наслідки. Редагуй лише незграбні формулювання.",
}


def classify_role(key: str) -> str:
    key = key.lower()
    if key.endswith(("_tt", "_tooltip")) or "_mtt_" in key:
        return "tooltip"
    if key.endswith((".t", "_title", "_button", "_label")):
        return "title"
    if key.startswith("desc_"):
        return "modifier_desc"
    if key.endswith((".d", ".desc")):
        return "event_desc"
    if key.endswith("_desc"):
        return "desc"
    if re.search(r"\.[a-h]$", key):
        return "option"
    return "other"


def review_role(key: str, words: int) -> str:
    role = classify_role(key)
    if role in {"title", "option"} or role == "other" and words <= 8:
        return "title"
    return "tooltip" if role == "tooltip" else "description"


def active_terms(language: str, text: str) -> dict[str, list[str]]:
    terms = {}
    for concept, translations in GLOSSARY.items():
        forms = translations.get(language, [])
        if any(re.search(rf"(?<!\w){re.escape(form)}(?!\w)", text, re.I) for form in forms):
            terms[concept] = forms
    return terms
