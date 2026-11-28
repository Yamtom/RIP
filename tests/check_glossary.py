"""Enforce docs/STYLE_GLOSSARY.md against the English localisation.

Run from the mod root:  python tests/check_glossary.py
Exit code 1 if anything drifts, so it can gate a merge.
"""
import re, glob, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ENTRY   = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\s*(\d*)\s*"(.*)"\s*$')
BRACKET = re.compile(r'\[[^\]]*\]')
COLOUR  = re.compile(r'§.')             # §Y opens a colour and §! closes it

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
    (r'\bprogressive\b',         "name the charter or the party that asks for the change"),
    (r'\bhuman rights\b',        "name the right: to buy land, to practise a trade"),
    (r'\bcitizenship\b',         "the town's burgess right, the privileges of the estate"),
    (r'\bgeopolitical\b',        "name the powers and the frontier between them"),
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
    (r'!',                                   "a full stop, or a plain order with no mark"),
    (r'^(?:Long live|Glory to|Death to)\b',  "say what the council orders"),
]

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


def check_value(key, value, vanilla=False):
    """Every (kind, found, wanted) the English value breaks."""
    # scripted-loc calls and colour codes are not prose
    val = COLOUR.sub("", BRACKET.sub("", value))
    found = []
    for pat, want in BANNED_SPELLING:
        if want in SPELLING_EXEMPT and re.search(SPELLING_EXEMPT[want], key):
            continue
        m = re.search(pat, val)
        if m:
            found.append(("spelling", m.group(0), want))
    if vanilla:             # vanilla prose: only the spellings are the mod's
        return found
    for kind, rules, flags in (("register", BANNED_REGISTER, re.I),
                               ("anachronism", BANNED_ANACHRONISM, re.I),
                               ("shout", BANNED_SHOUT, 0)):
        for pat, want in rules:
            m = re.search(pat, val, flags)
            if m:
                found.append((kind, m.group(0), want))
    return found


def self_test():
    broken = []
    for key, value, expected in SELF_TESTS:
        kinds = [kind for kind, _, _ in check_value(key, value)]
        if kinds != ([expected] if expected else []):
            broken.append("%s «%s»: очікувано %s, отримано %s" % (key, value, expected, kinds or None))
    return broken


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
            for kind, found, want in check_value(key, m.group(3), "vanilla_spelling" in p):
                fails.append((p, i, key, kind, found, want))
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
