"""Enforce docs/STYLE_GLOSSARY.md against the English localisation.

Run from the mod root:  python tests/check_glossary.py
Exit code 1 if anything drifts, so it can gate a merge.
"""
import re, glob, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ENTRY = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\s*(\d*)\s*"(.*)"\s*$')
# scripted-loc calls, variables, colour codes and line breaks are not prose
NON_PROSE = re.compile(r'\[[^\]]*\]|\$[^$]+\$|§.|\\n')

# Mask only the documented name, so the rest of the same string is still checked.
NAME_EXCEPTIONS = {
    "VLN": "Volyn",
    "POD": "Podolia",
    "RIP_COLONIAL_CANADA_RUTHENIAN": "Nova Volyn",
    "rip_colonize_canada_title": "Nova Volyn",
    "rip_colonize_canada_desc": "Nova Volyn",
    "rip_colonize_canada_kyiv_title": "Nova Volyn",
    "rip_colonize_canada_kyiv_desc": "Nova Volyn",
    "rip_colonize_canada_mid_title": "Nova Volyn",
    "rip_colonize_canada_mid_desc": "Nova Volyn",
    "rip_colonize_canada_compact_title": "Nova Volyn",
    "rip_colonize_canada_compact_desc": "Nova Volyn",
    "rip_colonize_canada_deep_title": "Nova Volyn",
    "rip_colonize_canada_deep_desc": "Nova Volyn",
    "rip_colonize_canada_flavor_tt": "Nova Volyn",
    "DON_ATAMAN_TITLE": "Don Ataman",
}

# Section 1: one form for one place or house.
BANNED_SPELLING = [
    (r'\bKiev(?:an)?\b',  "Kyiv, Kyivan"),
    (r'\bKharkov\b',      "Kharkiv"),
    (r'\bChernigov\b',    "Chernihiv"),
    (r'\bLw[oó]w\b|\bLvov\b|\bLemberg\b', "Lviv"),
    (r'\bPodolia\b',      "Podillia"),
    (r'\bVolyn\b',        "Volhynia"),
    (r'\bBrac[lł]aw\b',   "Bratslav"),
    (r'\bZaporizh(?:zh)?ia\w*|\bZaporog\w*', "Zaporozhia, Zaporozhian"),
    (r'\bDnipro\b|\bDniepr\b', "Dnieper"),
    (r'\bsotnya\b',       "sotnia"),
    (r'\bzimovnyk\b',     "zymivnyk"),
    (r'\bataman\b',       "otaman"),
    (r'\bKish Otaman\b',  "Kosh Otaman"),
    (r'\bGalich\b',       "Halych"),
    (r'\bKamieniec\b|\bKamenets\b', "Kamianets"),
    (r'\bWilno\b|\bVilna\b', "Vilnius"),
    (r'\b(?:Cracow|Krakow)\b', "Kraków"),
    (r'\bMoskva\b',       "Moscow"),
    (r'\bSublime Porte\b|\bIstanbul\b', "the Porte"),
    (r"\bRus\b(?!['’])",  "Rus'"),
    (r'\bHuszt',          "Khust"),
    (r'\bCaffa\b',        "Kaffa"),
    (r'\bVolga[ -]Bolgars?\b|\bBolgars\b', "Volga Bulgar (Bolgar is the city)"),
    (r'\bPereyaslav\b',   "Pereiaslav"),
    (r'\bCherkassy\b',    "Cherkasy"),
    (r'\bPoltawa\b',      "Poltava"),
    (r'\bUzhgorod\b',     "Uzhhorod"),
    (r'\bPrzemy[sś]l\b',  "Peremyshl"),
    (r'\bGalician-Lodomeria\b', "Galicia-Lodomeria"),
    (r'\bPolatsk\w*|\bTurau\w*|\bMstsisla\w*', "Polotsk, Turov, Mstislavl"),
    (r'\bNavahroud\w*|\bNovogrudok\b|\bNowogr[oó]dek\b', "Navahrudak"),
    # People and houses.
    (r'\bKhmelnytski\b|\bKhmelnitsk\w*', "Khmelnytsky"),
    (r'\bMazeppa\b',      "Mazepa"),
    (r'\bMogila\b',       "Mohyla"),
    (r'\bOstrogsk\w*|\bOstrozkyi\b', "Ostrozky"),
    (r'\bSanguszk\w*',    "Sanhushko"),
    (r'\bCzartorysk\w*|\bChartoryisk\w*', "Chortoryisky"),
    (r'\bOlelkovich\w*',  "Olelkovych"),
]
# Section 4: wanted form -> keys that may keep another one.
SPELLING_EXEMPT = {
    # The Belarusian branch and Byelorussian colonies speak their own forms.
    "Polotsk, Turov, Mstislavl": r'_belarus$|^RIP_COLONIAL_\w+_BYELORUSSIAN(?:_ADJ)?$',
}
# Section 3: sociology in place of the thing itself.
BANNED_REGISTER = [
    (r'\bidentity\b',   "name a concrete thing instead"),
    (r'\bdemocratic\b', "name the institution: the Rada, election by acclamation"),
    (r'\bdemocracy\b',  "Cossack liberties, the old liberties"),
    (r'\bethnic\b',     "name the peoples"),
    (r'\bideology\b',   "creed, doctrine"),
    (r'\bprogressive\b', "name who asks, and what they ask for"),
    (r'\bhuman rights\b', "name the right: land, a craft, a plea in the town court"),
    (r'\bintellectual potential\b', "name the result: schools, print shops, tolls"),
    (r'\bcitizenship\b',  "the town's burgess right, the privileges of the estate"),
    (r'\bgeopolitical\b', "name the powers and the frontier between them"),
]
# Section 3: words and notions younger than the centuries the game covers.
BANNED_ANACHRONISM = [
    (r'\bautocra(?:t|ts|cy|cies|tic|tically)\b',
                                 "name who rules and by what right: the Grand Prince, rule without the Rada"),
    (r'\bindustrial\b|\bindustriali[sz]\w*', "manufactories, ironworks, workshops"),
    (r'\binfrastructure\b',      "name it: roads, quays, warehouses, church foundations"),
    (r'\blogistic\w*',           "supply, wagons, magazines"),
    (r'\bsustainab\w*',          "say what keeps people fed"),
    (r'\bguerr?illas?\b|\bpartisans?\b', "ambush, raids from the woods"),
    (r'\bmilitari[sz](?:ed|ation)\b', "an armed frontier, more men under arms"),
    (r'\bnationalis[mt]\w*',     "the game calls it Separatism; otherwise name the people"),
    (r'\bnational (?:awakening|revival|consciousness|character)\b',
                                 "a revival of letters, schools, brotherhoods"),
    (r'\bmulticultur\w*|\bdiversity\b', "name the peoples and confessions"),
    (r'\bethnogenes\w*',         "name the peoples who mixed"),
    (r'\bintellectuals\b',       "scholars"),
    (r'\bimperialis\w*',         "empires, or the power by name"),
    (r'\bconservatives?\b|\breactionar\w*', "name who objects and what they defend"),
    (r'\bfreedom of movement\b', "name the right: to move, to leave an estate"),
    (r'\bConstitutional Assembly\b|\bConstituent Assembly\b', "the Great Sejm, the Rada"),
    (r'\bJosephine\b',           "the Galician cadastre"),
    (r'\bKryvbas\b',             "the ironworks on the Inhulets"),
    # Section 3a: no later age and no other world. "premier" as an adjective stays.
    (r"\bcommissars?\b|(?-i:\bPremier\b)|\bPeople's Republic\b|\bshogun\w*",
                                 "an office of this age and this country"),
]
# Options are the voice of the council (glossary section 3): no shouting, no slogans.
BANNED_SHOUT = [
    (r'!',                                       "a full stop, or a plain order with no mark"),
    (r'^\s*(?:Long live|Glory to|Death to)\b',   "say what the council orders"),
]
RULES = (("spelling", BANNED_SPELLING), ("register", BANNED_REGISTER),
         ("anachronism", BANNED_ANACHRONISM), ("shout", BANNED_SHOUT))

# (key, English value, kind the value must be rejected as, or None when it must pass)
SELF_TESTS = [
    ("k", "The Host holds Zaporizhia.", "spelling"),
    ("k", "The Zaporozhian Host crosses the Dnieper.", None),
    ("k", "Merchants ride to §YLwów§!.", "spelling"),
    ("k", "The Kievan chronicle.", "spelling"),
    ("k", "Envoys reach Polatsk.", "spelling"),
    ("wr.1.d_belarus", "Envoys reach Polatsk.", None),
    ("RIP_COLONIAL_BRAZIL_BYELORUSSIAN", "Novy Turau", None),
    ("k", "The Volga Bulgar traders of Bolgar.", None),
    ("DON_ATAMAN_TITLE", "Don Ataman", None),
    ("k", "A §Yguerrilla§! war.", "anachronism"),
    ("k", "Conservative magnates object.", "anachronism"),
    ("k", "The Premier speaks.", "anachronism"),
    ("k", "Our premier regiments muster.", None),
    ("k", "An industrious town of old liberties.", None),
    ("k", "A democratic custom.", "register"),
    ("k", "Rally the faithful!", "shout"),
    ("k", "Long live the Host", "shout"),
    ("k", "§YThe Rada meets.§!", None),
    ("k", "[Root.GetName] sends a letter.", None),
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
        for kind, rules in RULES:
            for pattern, preferred in rules:
                if preferred in SPELLING_EXEMPT and re.search(SPELLING_EXEMPT[preferred], key):
                    continue
                match = re.search(pattern, prose, re.I)
                if match:
                    yield line_no, key, kind, match.group(), preferred


def self_test():
    broken = []
    for key, value, expected in SELF_TESTS:
        kinds = [violation[2] for violation in scan_text(f' {key}:0 "{value}"')]
        if kinds != ([expected] if expected else []):
            broken.append("%s «%s»: очікувано %s, отримано %s" % (key, value, expected, kinds or None))
    return broken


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
    broken = self_test()
    if broken:
        print("самоперевірка глосарію зламана:\n  " + "\n  ".join(broken))
        sys.exit(1)
    fails = scan()
    if not fails:
        print("глосарій дотримано ✓ (самоперевірок: %d)" % len(SELF_TESTS))
        sys.exit(0)
    print("порушень глосарію: %d\n" % len(fails))
    for p, i, key, kind, found, want in fails[:40]:
        print("  %s:%d  [%s]" % (os.path.relpath(p), i, kind))
        print("     %s — «%s» -> %s" % (key, found, want))
    if len(fails) > 40:
        print("  … ще %d" % (len(fails) - 40))
    sys.exit(1)
