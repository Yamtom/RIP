"""Enforce docs/STYLE_GLOSSARY.md against the English localisation.

Run from the mod root:  python tests/check_glossary.py
Exit code 1 if anything drifts, so it can gate a merge.
"""
import re, glob, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ENTRY   = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\s*(\d*)\s*"(.*)"\s*$')
BRACKET = re.compile(r'\[[^\]]*\]')

# Country display names are deliberate - see glossary section 4.
# KHK/KHK_ADJ used to be exempt (flat "Kharkov Host"/"Kharkovian") but as of
# the dynamic Cossack Host naming pass the tag's own name is the plain
# "Kharkiv"/"Kharkivian" spelling, so the general rule now applies to it too.
SKIP_KEYS = {"VLN", "POD", "VOL", "ZAZ", "VLN_ADJ", "POD_ADJ",
             # A cultural colony name follows local transcription, like VLN.
             "RIP_COLONIAL_CANADA_RUTHENIAN",
             # These missions name the same Canadian colony by that transcription.
             "rip_colonize_canada_title", "rip_colonize_canada_desc",
             "rip_colonize_canada_flavor_tt",
             # The Don host really is an ataman. The rule is about our otamans.
             "DON_ATAMAN_TITLE"}

BANNED_SPELLING = [
    (r'\bKiev\b',         "Kyiv"),
    (r'\bKharkov\b',      "Kharkiv"),
    (r'\bChernigov\b',    "Chernihiv"),
    (r'\bLwow\b|\bLemberg\b', "Lviv"),
    (r'\bPodolia\b',      "Podillia"),
    (r'\bVolyn\b',        "Volhynia"),
    (r'\bBraclaw\b',      "Bratslav"),
    (r'\bZaporizhz?hia\b', "Zaporozhia"),
    (r'\bDnipro\b',       "Dnieper"),
    (r'\bsotnya\b',       "sotnia"),
    (r'\b[Aa]taman\b',    "otaman"),
    (r'\bKish Otaman\b',  "Kosh Otaman"),
    # Glossary section 1 lists these too, and they were never enforced -
    # which is how "neither Moscow nor Istanbul" survived in ZAZ_HET_missions.
    (r'\bGalich\b',       "Halych"),
    (r'\bKamieniec\b|\bKamenets\b', "Kamianets"),
    (r'\bWilno\b|\bVilna\b', "Vilnius"),
    (r'\bCracow\b',       "Kraków"),
    (r'\bMoskva\b',       "Moscow"),
    (r'\bSublime Porte\b|\bIstanbul\b', "the Porte"),
    (r"\bRus\b(?!['’])", "Rus'"),
    (r'\bHuszt',          "Khust"),
    (r'\bCaffa\b',        "Kaffa"),
    (r'\bVolga-Bolgar\b', "Volga Bulgar (Bolgar is the city)"),
]
BANNED_REGISTER = [
    (r'\bidentity\b',   "name a concrete thing instead"),
    (r'\bdemocratic\b', "name the institution: the Rada, election by acclamation"),
    (r'\bdemocracy\b',  "Cossack liberties, the old liberties"),
    (r'\bethnic\b',     "name the peoples"),
    (r'\bideology\b',   "creed, doctrine"),
    # Nineteenth- and twentieth-century political vocabulary (glossary section 3).
    (r'\bprogressive\b',         "name the charter or the party that asks for the change"),
    (r'\bhuman rights\b',        "name the right: to buy land, to practise a trade"),
    (r'\bcitizenship\b',         "the town's burgess right, the privileges of the estate"),
    (r'\bconservative voices\b', "name who objects: the clergy, the magnates, the guilds"),
    (r'\bgeopolitical\b',        "name the powers and the frontier between them"),
    (r'\bautocra(?:t|ts|cy|cies|tic|tically)\b',
                                 "name who rules and by what right: the Grand Prince, rule without the Rada"),
]
# Options are the voice of the council (glossary section 3): no shouting, no slogans.
BANNED_SHOUT = [
    (r'!',                                   "a full stop, or a plain order with no mark"),
    (r'^(?:Long live|Glory to|Death to)\b',  "say what the council orders"),
]
COLOUR = re.compile(r'§.')             # §Y opens a colour and §! closes it

def scan():
    fails = []
    files = sorted(glob.glob("localisation/*_l_english.yml")
                 + glob.glob("localisation/replace/*_l_english.yml"))
    for p in files:
        if "untranslated" in p:            # carried English, checked at source
            continue
        for i, line in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
            m = ENTRY.match(line)
            if not m or m.group(1) in SKIP_KEYS:
                continue
            key = m.group(1)
            val = BRACKET.sub("", m.group(3))      # scripted-loc calls are not prose
            for pat, want in BANNED_SPELLING:
                if re.search(pat, val):
                    fails.append((p, i, key, "spelling", re.search(pat, val).group(0), want))
            if "vanilla_spelling" in p:        # vanilla prose: only the spellings are the mod's
                continue
            for pat, want in BANNED_REGISTER:
                if re.search(pat, val, re.I):
                    fails.append((p, i, key, "register", re.search(pat, val, re.I).group(0), want))
            plain = COLOUR.sub("", val)
            for pat, want in BANNED_SHOUT:
                if re.search(pat, plain):
                    fails.append((p, i, key, "shout", re.search(pat, plain).group(0), want))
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
