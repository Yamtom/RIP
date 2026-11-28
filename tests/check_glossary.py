"""Enforce docs/STYLE_GLOSSARY.md against the English localisation.

Run from the mod root:  python tests/check_glossary.py
Exit code 1 if anything drifts, so it can gate a merge.
"""
import re, glob, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ENTRY = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\s*(\d*)\s*"(.*)"\s*$')
NON_PROSE = re.compile(r'\[[^\]]*\]|\$[^$]+\$|§.|\\n')

# Mask only the documented name, so the rest of the same string is still checked.
NAME_EXCEPTIONS = {
    "VLN": "Volyn",
    "POD": "Podolia",
    "RIP_COLONIAL_CANADA_RUTHENIAN": "Nova Volyn",
    "rip_colonize_canada_title": "Nova Volyn",
    "rip_colonize_canada_desc": "Nova Volyn",
    "rip_colonize_canada_flavor_tt": "Nova Volyn",
    "DON_ATAMAN_TITLE": "Don Ataman",
}

BANNED_SPELLING = [
    (r'\bKiev\b',         "Kyiv"),
    (r'\bKharkov\b',      "Kharkiv"),
    (r'\bChernigov\b',    "Chernihiv"),
    (r'\bLw[oó]w\b|\bLemberg\b', "Lviv"),
    (r'\bPodolia\b',      "Podillia"),
    (r'\bVolyn\b',        "Volhynia"),
    (r'\bBrac[lł]aw\b',   "Bratslav"),
    (r'\bZaporizhz?hia\b', "Zaporozhia"),
    (r'\bDnipro\b',       "Dnieper"),
    (r'\bsotnya\b',       "sotnia"),
    (r'\bzimovnyk\b',     "zymivnyk"),
    (r'\bataman\b',        "otaman"),
    (r'\bKish Otaman\b',  "Kosh Otaman"),
    (r'\bGalich\b',       "Halych"),
    (r'\bKamieniec\b|\bKamenets\b', "Kamianets"),
    (r'\bWilno\b|\bVilna\b', "Vilnius"),
    (r'\b(?:Cracow|Krakow)\b', "Kraków"),
    (r'\bMoskva\b',       "Moscow"),
    (r'\bSublime Porte\b|\bIstanbul\b', "the Porte"),
]
BANNED_REGISTER = [
    (r'\bidentity\b',   "name a concrete thing instead"),
    (r'\bdemocratic\b', "name the institution: the Rada, election by acclamation"),
    (r'\bdemocracy\b',  "Cossack liberties, the old liberties"),
    (r'\bethnic\b',     "name the peoples"),
    (r'\bideology\b',   "creed, doctrine"),
    (r'\bprogressive\b', "name who asks, and what they ask for"),
    (r'\bhuman rights\b', "name the right: land, a craft, a plea in the town court"),
    (r'\bintellectual potential\b', "name the result: schools, print shops, tolls"),
]

def scan_text(text):
    for line_no, line in enumerate(text.splitlines(), 1):
        entry = ENTRY.match(line)
        if not entry:
            continue
        key, _, prose = entry.groups()
        prose = NON_PROSE.sub(" ", prose)
        allowed_name = NAME_EXCEPTIONS.get(key)
        if allowed_name:
            prose = re.sub(rf"(?<!\w){re.escape(allowed_name)}(?!\w)", " ", prose)
        for kind, rules in (("spelling", BANNED_SPELLING), ("register", BANNED_REGISTER)):
            for pattern, preferred in rules:
                match = re.search(pattern, prose, re.I)
                if match:
                    yield line_no, key, kind, match.group(), preferred


def scan():
    fails = []
    files = sorted(glob.glob("localisation/*_l_english.yml")
                 + glob.glob("localisation/replace/*_l_english.yml"))
    for path in files:
        if "untranslated" in path:  # carried English, checked at source
            continue
        with open(path, encoding="utf-8-sig") as source:
            fails.extend((path, *violation) for violation in scan_text(source.read()))
    return fails

if __name__ == "__main__":
    fails = scan()
    if not fails:
        print("глосарій дотримано ✓")
        sys.exit(0)
    print("порушень глосарію: %d\n" % len(fails))
    for p, i, key, kind, found, want in fails[:40]:
        print("  %s:%d  [%s]" % (os.path.relpath(p), i, kind))
        print("     %s — «%s» -> %s" % (key, found, want))
    if len(fails) > 40:
        print("  … ще %d" % (len(fails) - 40))
    sys.exit(1)
