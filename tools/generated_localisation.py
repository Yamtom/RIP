"""Apply saved translations to generator-owned localisation."""
from functools import lru_cache
import json
from pathlib import Path

from localisation_replace_layout import ENTRY_RE

DATA = Path(__file__).with_name("data")
TRANSLATED_LANGUAGES = {"french", "german", "spanish"}


@lru_cache(maxsize=len(TRANSLATED_LANGUAGES))
def translations(language: str) -> dict[str, tuple[str, str]]:
    return json.loads((DATA / f"{language}_generated_loc.json").read_text(encoding="utf-8"))


def render_localisation(language: str, source: str) -> str:
    if language not in TRANSLATED_LANGUAGES:
        return source
    saved = translations(language)
    output: list[str] = []
    for line in source.splitlines(keepends=True):
        match = ENTRY_RE.fullmatch(line.rstrip("\r\n"))
        entry = saved.get(match[1]) if match else None
        if entry and match[3] == entry[0]:
            start, end = match.span(3)
            line = line[:start] + entry[1] + line[end:]
        output.append(line)
    return "".join(output)
