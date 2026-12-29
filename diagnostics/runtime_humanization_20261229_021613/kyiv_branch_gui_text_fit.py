"""A French, German or Spanish string may not overflow a fixed-size GUI text box that the English string fits.

Every `instantTextBoxType` in interface/*.gui that has a font, `maxWidth`, `maxHeight` and a
text key defined by the mod is wrapped with the installed game's bitmap font (the same
advance widths and greedy word wrap as check_church_text_fit.py). A box overflows when it needs
more rows than `maxHeight` allows or one row is wider than `maxWidth`. The rule is relative:
English was laid out by hand, so a box that already overflows in English is left alone, but
a translation must not be the one that breaks it. Text that comes from a custom-localisation
call or a named placeholder such as `[Root.GetName]` is measured as the word "Commonwealth" in
every language, so the comparison is fair; keys of the `rip_church_*` fields belong to
check_church_text_fit.py, which resolves their alternatives exactly.

Without an installed EU4 the check says so and passes, like the other font checks.
"""
import re
import sys

from clausewitz_testlib import ROOT, vanilla_root
from church_testlib import parse

LANGUAGES = ("english", "french", "german", "spanish")
STAND_IN = "Commonwealth"


def children(entries):
    for kind, body in entries:
        if isinstance(body, list):
            yield kind, dict(body)
            yield from children(body)


def load_font(game, name):
    data = (game / "gfx/fonts" / (name + ".fnt")).read_text(encoding="latin1")
    return (int(re.search(r"lineHeight=(\d+)", data)[1]),
            {int(k): int(v) for k, v in re.findall(r"char\s+id=(\d+).*?xadvance=(-?\d+)", data)})


def rows_needed(text, font, width):
    """Greedy word wrap on `\\n`-separated paragraphs; returns (rows, widest row in pixels)."""
    line, advance = font

    def pixels(value):
        return sum(advance.get(ord(c), 8) for c in value)

    rows = []
    for paragraph in text.split(r"\n"):
        current = ""
        for word in paragraph.split():
            candidate = (current + " " + word).strip()
            if current and pixels(candidate) > width:
                rows.append(current)
                current = word
            else:
                current = candidate
        rows.append(current)
    return len(rows), max(pixels(row) for row in rows)


def overflows(text, font, width, height):
    rows, widest = rows_needed(text, font, width)
    return rows * font[0] > height or widest > width


def catalogue(language):
    loc = {}
    files = sorted((ROOT / "localisation").glob(f"*_l_{language}.yml")) + sorted(
        (ROOT / "localisation/replace").glob(f"*_l_{language}.yml"))
    for path in files:
        for key, value in re.findall(r'^ ([A-Za-z0-9_.\-]+):\d*\s+"(.*)"\s*$',
                                     path.read_text(encoding="utf-8-sig"), re.M):
            loc[key] = value
    return loc


def expand(loc, key, depth=0):
    value = re.sub(r"§.", "", loc.get(key, key))
    if depth < 5:
        value = re.sub(r"\$([A-Za-z0-9_.\-]+)\$", lambda m: expand(loc, m[1], depth + 1), value)
    return re.sub(r"\[[^\]]*\]", STAND_IN, value)


def mod_boxes():
    """(file, box name, text key, font name, maxWidth, maxHeight) for every fixed-size mod text box."""
    boxes = []
    for path in sorted((ROOT / "interface").glob("*.gui")):
        tree = parse(path.read_bytes().decode("utf-8", "replace").lstrip("﻿"))
        for kind, field in children(tree):
            if kind == "instantTextBoxType" and all(k in field for k in ("text", "font", "maxWidth", "maxHeight")):
                key = field["text"].strip('"')
                if not key.startswith("rip_church_"):
                    boxes.append((path.name, field.get("name", "?"), key, field["font"].strip('"'),
                                  int(field["maxWidth"]), int(field["maxHeight"])))
    return boxes


def main():
    game = vanilla_root()
    if not game:
        print("GUI TEXT FIT: SKIPPED (installed EU4 not found, no font metrics)")
        return 0
    fonts = {}
    # Planted cases: a long German sentence must overflow a one-line box, a short one must not.
    probe = load_font(game, "vic_18")
    assert overflows("Bringen Sie die Regierungskoalition ins Gleichgewicht und dämmen Sie die "
                     "Gerichtsdekadenz ein.", probe, 434, 22)
    assert not overflows("Koalition ausgleichen.", probe, 434, 22)

    loc = {language: catalogue(language) for language in LANGUAGES}
    boxes = mod_boxes()
    problems, measured = [], 0
    for file, name, key, font_name, width, height in boxes:
        if key not in loc["english"]:
            continue
        if font_name not in fonts:
            fonts[font_name] = load_font(game, font_name)
        font = fonts[font_name]
        measured += 1
        if overflows(expand(loc["english"], key), font, width, height):
            continue
        for language in LANGUAGES[1:]:
            text = expand(loc[language], key)
            if overflows(text, font, width, height):
                rows, widest = rows_needed(text, font, width)
                problems.append(f"{language} {file}::{name} ({key}): {rows} rows x {font[0]} px in "
                                f"{width} x {height}, widest {widest}: {loc[language].get(key, '')}")
    if problems:
        print("GUI TEXT FIT: FAIL")
        for item in problems:
            print("  -", item)
        return 1
    print(f"GUI TEXT FIT: PASS ({measured} fixed-size text boxes, no translation overflows where English fits)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
