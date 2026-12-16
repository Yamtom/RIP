"""Static contract for common/province_names after the split by country.

This directory has been silently wrong twice. Both times the cause was the same
assumption - that consecutive province ids lie next to each other on the map - and
both times it survived because nothing checked it: `check_script_layer.py` audits
only files named for a country tag, so the culture files were never looked at at
all, and `check_glossary.py` reads only `localisation/*.yml`, so the toponyms that
live here were never held to the glossary either.

What this enforces:

  1. Every id exists in vanilla's definition.csv and is a land province in an area.
  2. Every renamed province lies inside a region the mod is actually set in, unless
     the file deliberately reaches further (the Ruthenian culture file does).
  3. Names are plain ASCII. Vanilla stores these files as Windows-1252; a UTF-8
     diacritic here renders as mojibake in game and cannot be seen from the script.
  4. No settlement founded after 1750. The game ends in 1821, most of it is played
     long before, and the file this replaced named nine such places.
  5. No file name collides with one vanilla ships, because a mod file of the same
     name replaces vanilla's outright instead of layering under it.
  6. A tag file does not merely repeat its own culture file. EU4 resolves names per
     province - tag, then culture, then culture group - so a repeated entry is dead
     weight that hides which states actually disagree.

Run from the mod root:  python tests/check_province_names.py
Exit code 1 on any violation, so it can gate a merge.
"""

from __future__ import annotations

import io
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clausewitz_testlib import ROOT, vanilla_root, vanilla_installation_root, vanilla_version  # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

PN_DIR = ROOT / "common" / "province_names"
EU4_DIR = vanilla_root()
EXT_DONOR_SNAPSHOT = ROOT.parent / "RIP.diagnostics/vanilla_donors/eu4_1.30.3"
LOCAL_DONOR_SNAPSHOT = ROOT / "diagnostics/vanilla_donors/eu4_1.30.3"
DONOR_SNAPSHOT = EXT_DONOR_SNAPSHOT if (EXT_DONOR_SNAPSHOT / "map/definition.csv").is_file() else LOCAL_DONOR_SNAPSHOT
DONOR_DIR = DONOR_SNAPSHOT if (DONOR_SNAPSHOT / "map/definition.csv").is_file() else vanilla_installation_root()

ENTRY = re.compile(r'^\s*(\d+)\s*=\s*"([^"]*)"\s*(?:#.*)?$')
ASCII_NAME = re.compile(r"^[A-Za-z0-9 '\-.()/]+$")

# Regions the mod is set in. A tag file that reaches outside one of these is
# almost certainly the consecutive-id mistake again.
MOD_REGIONS = {
    "ruthenia_region", "crimea_region", "poland_region", "carpathia_region",
    "baltic_region", "russia_region", "balkan_region", "caucasia_region",
    "ural_region",
}
# Culture files legitimately name the whole world - vanilla's east_slavic.txt does.
WORLD_FILES = {
    "ruthenian.txt", "byelorussian.txt", "rusyn.txt",
    "ruthenian_new.txt", "byelorussian_new.txt",
    "ruthenian_west_ruthenian.txt", "ruthenian_west_slavic.txt",
    "byelorussian_west_ruthenian.txt", "byelorussian_west_slavic.txt",
    "rusyn_new.txt", "rusyn_new_new.txt",
    "rusyn_west_ruthenian.txt", "rusyn_west_slavic.txt",
}
TRANSITION_FILES = {
    "ruthenian_new.txt": "ruthenian.txt",
    "ruthenian_west_ruthenian.txt": "ruthenian.txt",
    "ruthenian_west_slavic.txt": "ruthenian.txt",
    "byelorussian_new.txt": "byelorussian.txt",
    "byelorussian_west_ruthenian.txt": "byelorussian.txt",
    "byelorussian_west_slavic.txt": "byelorussian.txt",
    "rusyn_new.txt": "rusyn.txt",
    "rusyn_new_new.txt": "rusyn.txt",
    "rusyn_west_ruthenian.txt": "rusyn.txt",
    "rusyn_west_slavic.txt": "rusyn.txt",
}

# Founded, or first given this name, after 1750.
POST_1750 = {
    "ekaterinoslav", "katerynoslav", "yekaterinoslav", "sevastopol", "sebastopol",
    "nikolaev", "mykolayiv", "nikolayev", "kherson", "cherson", "odessa", "odesa",
    "novocherkassk", "stavropol", "simferopol", "melitopol", "mariupol",
    "luhansk", "lugansk", "donetsk", "dnipropetrovsk", "zaporizhzhia",
    "yelisavetgrad", "elisavetgrad", "tiraspol", "pavlograd", "berdiansk",
    "feodosia", "feodosiya", "yevpatoriya", "evpatoria", "vladivostok",
    "blagoveshchensk", "novorossiysk", "pyatigorsk", "vladikavkaz",
    "yekaterinodar", "ekaterinodar", "krasnodar", "elista",
    "tichoretsk", "tichorieck", "maikop", "grozny", "petrovsk",
    "elisavetpol", "beloyarskiy", "bielojarskij",
}
# Full fallback chain metadata for every tag and base culture shipped in common/province_names.
TAG_META = {
    "CRI": ("crimean", "tartar"),
    "HET": ("ruthenian", "east_slavic"),
    "HLC": ("ruthenian", "east_slavic"),
    "HUN": ("hungarian", "carpathian"),
    "KHK": ("ruthenian", "east_slavic"),
    "KIE": ("ruthenian", "east_slavic"),
    "KRU": ("ruthenian", "east_slavic"),
    "LIT": ("lithuanian", "baltic"),
    "MOS": ("russian", "east_slavic"),
    "PDL": ("ruthenian", "east_slavic"),
    "PLC": ("polish", "west_slavic"),
    "POL": ("polish", "west_slavic"),
    "RUS": ("russian", "east_slavic"),
    "UZH": ("rusyn", "east_slavic"),
    "VLN": ("ruthenian", "east_slavic"),
    "ZAZ": ("ruthenian", "east_slavic"),
}
BASE_CULTURE_META = {
    "ruthenian": "east_slavic",
    "byelorussian": "east_slavic",
    "rusyn": "east_slavic",
}
# Which culture file each tag falls through to, for the redundancy rule.
FALLBACK = {
    "KIE.txt": "ruthenian.txt", "KRU.txt": "ruthenian.txt", "HET.txt": "ruthenian.txt",
    "ZAZ.txt": "ruthenian.txt", "VLN.txt": "ruthenian.txt", "HLC.txt": "ruthenian.txt",
    "PDL.txt": "ruthenian.txt", "KHK.txt": "ruthenian.txt", "PRL.txt": "ruthenian.txt",
    "ODS.txt": "ruthenian.txt", "UZH.txt": "rusyn.txt",
    "MSK.txt": "byelorussian.txt", "VTB.txt": "byelorussian.txt",
    "MSL.txt": "byelorussian.txt", "BLR.txt": "byelorussian.txt",
    "CHR.txt": "ruthenian.txt",
}


def top_blocks(text: str):
    """Brace-aware. area.txt nests `color = { r g b }`, and the naive
    `([a-z_0-9]+)\\s*=\\s*\\{([^{}]*)\\}` regex swallows the colour instead of the
    area: it loses 182 provinces and mislabels 90. Everything here depends on the
    area being right, so it is parsed properly."""
    i, pattern = 0, re.compile(r"([a-z_0-9]+)\s*=\s*\{")
    while True:
        m = pattern.search(text, i)
        if not m:
            return
        depth, j = 1, m.end()
        while depth and j < len(text):
            depth += (text[j] == "{") - (text[j] == "}")
            j += 1
        yield m.group(1), text[m.end():j - 1]
        i = j


def load_map(eu4: str):
    defn = {}
    for line in io.open(os.path.join(eu4, "map", "definition.csv"),
                        encoding="cp1252", errors="replace"):
        parts = line.split(";")
        if len(parts) > 4 and parts[0].isdigit():
            defn[int(parts[0])] = parts[4].strip()

    area_of = {}
    atext = re.sub(r"#.*", "", io.open(os.path.join(eu4, "map", "area.txt"),
                                       encoding="cp1252", errors="replace").read())
    for name, body in top_blocks(atext):
        inner = re.sub(r"[a-z_0-9]+\s*=\s*\{[^{}]*\}", "", body)
        for token in inner.split():
            if token.isdigit():
                area_of[int(token)] = name

    region_of = {}
    rtext = re.sub(r"#.*", "", io.open(os.path.join(eu4, "map", "region.txt"),
                                       encoding="cp1252", errors="replace").read())
    for name, body in top_blocks(rtext):
        if name.endswith("_region"):
            for area in re.findall(r"([a-z_0-9]+_area)", body):
                region_of[area] = name
    return defn, area_of, region_of


def parse(path: Path):
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    rows = []
    for number, line in enumerate(text.split("\n"), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = ENTRY.match(line)
        if m:
            rows.append((int(m.group(1)), m.group(2), number))
        else:
            rows.append((None, line, number))
    return rows, raw


def fold_ascii(name: str) -> str:
    import unicodedata
    s = name.replace("ł", "l").replace("Ł", "L").replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).casefold()


def load_vanilla_name_layers(eu4: str | Path, land_pids: set[int]):
    prov_loc: dict[int, str] = {}
    for p in sorted((Path(eu4) / "localisation").glob("*_l_english.yml")):
        text = p.read_text(encoding="utf-8-sig", errors="replace")
        for m in re.finditer(r'^\s*PROV(\d+):\d*\s+"([^"]+)"', text, re.M):
            pid = int(m.group(1))
            if pid in land_pids:
                prov_loc[pid] = m.group(2)

    van_pn: dict[str, dict[int, str]] = {}
    for p in sorted((Path(eu4) / "common" / "province_names").glob("*.txt")):
        entries: dict[int, str] = {}
        text = p.read_bytes().decode("cp1252", errors="replace")
        for m in re.finditer(r'^\s*(\d+)\s*=\s*"([^"]+)"', text, re.M):
            pid = int(m.group(1))
            if pid in land_pids:
                entries[pid] = m.group(2)
        van_pn[p.stem] = entries
    return prov_loc, van_pn


def audit(eu4: str | Path | None) -> list[str]:
    # Structural checks remain live without compatible game data. The donor
    # map may illustrate coverage but cannot certify a 1.37 province contract.
    defn, area_of, region_of = load_map(eu4) if eu4 else ({}, {}, {})
    vanilla_files = {p.name for p in Path(eu4, "common", "province_names").glob("*.txt")} if eu4 else set()
    failures: list[str] = []
    parsed: dict[str, dict[int, str]] = {}

    for path in sorted(PN_DIR.glob("*.txt")):
        rel = f"common/province_names/{path.name}"
        if path.name in vanilla_files:
            failures.append(
                f"{rel}: vanilla ships a file with this name, so the mod replaces it "
                f"instead of layering under it - rename, or copy vanilla's entries in")
        rows, raw = parse(path)
        if raw[:3] == b"\xef\xbb\xbf":
            failures.append(f"{rel}: has a UTF-8 BOM")
        seen: dict[int, str] = {}
        for pid, name, line in rows:
            if pid is None:
                failures.append(f"{rel}:{line}: not a `<id> = \"<Name>\"` entry: {name.strip()!r}")
                continue
            if pid in seen:
                failures.append(f"{rel}:{line}: province {pid} named twice "
                                f"({seen[pid]!r} then {name!r})")
                continue
            seen[pid] = name
            if eu4 and pid not in defn:
                failures.append(f"{rel}:{line}: province {pid} does not exist")
                continue
            area = area_of.get(pid)
            if eu4 and not area:
                failures.append(f"{rel}:{line}: province {pid} ({defn[pid]}) is in no "
                                f"area - a sea zone or wasteland never shows a name")
                continue
            if not ASCII_NAME.match(name):
                failures.append(f"{rel}:{line}: {name!r} is not plain ASCII - vanilla "
                                f"stores these files as Windows-1252")
            key = name.casefold()
            hit = next((bad for bad in POST_1750 if bad in key), None)
            if hit:
                failures.append(f"{rel}:{line}: {name!r} names a place founded after "
                                f"1750 ({hit}); the game ends in 1821")
            region = region_of.get(area, "")
            if eu4 and path.name not in WORLD_FILES and region not in MOD_REGIONS:
                failures.append(f"{rel}:{line}: renames {pid} to {name!r}, but {pid} is "
                                f"{defn[pid]} in {area} ({region or 'no region'}) - far "
                                f"outside this tag's horizon")
        header_match = re.search(r"(?m)^#\s*Entries:\s*(\d+)\.", raw.decode("utf-8-sig", errors="replace"))
        if header_match and int(header_match.group(1)) != len(seen):
            failures.append(f"{rel}: header '# Entries: {header_match.group(1)}.' != actual {len(seen)}")
        parsed[path.name] = seen

    for name_of_file, seen in parsed.items():
        # Two provinces with the same label in one file is not a script error but
        # it is unreadable on the map, and it is how a transplanted colonial name
        # collides with the homeland one it was copied from.
        by_name = defaultdict(list)
        for pid, name in seen.items():
            by_name[name].append(pid)
        for name, pids in sorted(by_name.items()):
            if len(pids) > 1:
                failures.append(
                    f"common/province_names/{name_of_file}: {name!r} is given to "
                    f"{len(pids)} provinces ({', '.join(str(p) for p in sorted(pids))})")

    for tag, culture in FALLBACK.items():
        if tag not in parsed or culture not in parsed:
            continue
        repeats = [pid for pid, name in parsed[tag].items()
                   if parsed[culture].get(pid) == name]
        if repeats:
            sample = ", ".join(str(p) for p in sorted(repeats)[:6])
            failures.append(
                f"common/province_names/{tag}: {len(repeats)} entries repeat "
                f"{culture} verbatim ({sample}) - EU4 falls through per province, so "
                f"these change nothing and hide who actually disagrees")
        effective = {**parsed[culture], **parsed[tag]}
        labels = {}
        for pid, name in effective.items():
            previous = labels.setdefault(name.casefold(), pid)
            if previous != pid:
                failures.append(f"{tag}: {name} is used at {previous} and {pid} after culture fallback")
    if "KIE.txt" in parsed:
        kyiv = {**parsed["ruthenian.txt"], **parsed["KIE.txt"]}
        for pid, label in {290: "Poltava", 291: "Kharkiv"}.items():
            if kyiv.get(pid) != label:
                failures.append(f"KIE: expected {label} at {pid}")
    for alias, base in TRANSITION_FILES.items():
        if base in parsed and parsed.get(alias) != parsed[base]:
            failures.append(f"common/province_names/{alias}: transition culture must retain the complete {base} name map")
    # Poland and the Commonwealth both used the old ASCII spelling "Luck".
    for tag in ("POL.txt", "PLC.txt"):
        if parsed.get(tag, {}).get(279) != "Lutsk":
            failures.append(f"{tag}: province 279 must be named Lutsk")
    # A valid province ID can still land on the opposite bank. Check the
    # effective label, including the fallback after forming the Hetmanate.
    for tag in ("ZAZ.txt", "HET.txt"):
        if tag not in parsed:
            continue
        effective = {**parsed.get(FALLBACK[tag], {}), **parsed[tag]}
        expected = {2406: "Inhul", 2411: "Samar", 2412: "Kalmius", 287: "Kuban",
                    2195: "Adyghe", 2413: "Tyn", 2414: "Azaraba", 284: "Krym"}
        if tag == "ZAZ.txt":
            expected.update({283: "Zaporizhia", 1974: "Oleshky"})
        for pid, label in expected.items():
            if effective.get(pid) != label:
                failures.append(f"{tag}: expected {label} at {pid}, got {effective.get(pid)!r}")

    if eu4:
        prov_loc, van_pn = load_vanilla_name_layers(eu4, set(area_of))
        if prov_loc:
            checks = [
                (tag, tag, culture, group)
                for tag, (culture, group) in sorted(TAG_META.items())
                if f"{tag}.txt" in parsed
            ] + [
                (f"CULT:{culture}", None, culture, group)
                for culture, group in sorted(BASE_CULTURE_META.items())
                if f"{culture}.txt" in parsed
            ]
            for label, tag, culture, group in checks:
                eff = dict(prov_loc)
                for layer in (
                    van_pn.get(group, {}),
                    parsed.get(f"{group}.txt", {}),
                    van_pn.get(culture, {}),
                    parsed.get(f"{culture}.txt", {}),
                ):
                    eff.update(layer)
                if tag:
                    eff.update(van_pn.get(tag, {}))
                    eff.update(parsed.get(f"{tag}.txt", {}))
                touched = set(parsed.get(f"{culture}.txt", {}))
                if tag:
                    touched |= set(parsed.get(f"{tag}.txt", {}))

                by_fold = defaultdict(list)
                for pid, name in eff.items():
                    by_fold[fold_ascii(name)].append((pid, name))
                for _, items in sorted(by_fold.items()):
                    if len(items) > 1 and any(pid in touched for pid, _ in items):
                        failures.append(f"{label}: effective collision {items} after full fallback")

                check_regs = MOD_REGIONS - ({"ural_region"} if culture == "polish" else set())
                for pid, name in sorted(eff.items()):
                    if region_of.get(area_of.get(pid, ""), "") in check_regs:
                        low = fold_ascii(name)
                        hit = next((bad for bad in POST_1750 if bad in low), None)
                        if hit:
                            failures.append(
                                f"{label}: effective name {name!r} at {pid} leaks post-1750 name ({hit}) via fallback"
                            )
    return failures


def self_test(eu4: str) -> int:
    """The mod's orphan-event check was silent from the day it was written. Plant a
    violation of each rule and confirm this one is not."""
    import tempfile
    global PN_DIR
    real = PN_DIR
    defn, area_of, _ = load_map(eu4)
    sea = next(pid for pid in sorted(defn) if pid not in area_of)
    planted = {
        "sea zone or wasteland": '%d = "Nowhere"\n' % sea,
        "does not exist": '999999 = "Atlantis"\n',
        "not plain ASCII": '289 = "Cherni\u0301hiv"\n',
        "founded after 1750": '289 = "Sevastopol"\n',
        "named twice": '289 = "A"\n289 = "B"\n',
        "not a `<id>": 'chernihiv = "yes"\n',
        "is given to 2 provinces": '289 = "Twice"\n290 = "Twice"\n',
        "header '# Entries:": '# Entries: 99.\n289 = "Mismatch"\n',
    }
    bad = 0
    for expect, body in planted.items():
        with tempfile.TemporaryDirectory() as tmp:
            PN_DIR = Path(tmp)
            (PN_DIR / "ZZZ.txt").write_text(body, encoding="utf-8")
            found = audit(eu4)
            if not any(expect in f for f in found):
                print(f"SELF-TEST FAILED: planting {expect!r} produced {found}")
                bad += 1
    PN_DIR = real
    if not bad:
        print("self-test: all %d planted violations were caught" % len(planted))
    return bad


def main() -> int:
    if "--self-test" in sys.argv:
        fixture_map = EU4_DIR or DONOR_DIR
        if not fixture_map:
            print("PROVINCE NAME SELF-TEST: map fixtures unavailable")
            return 1
        return 1 if self_test(fixture_map) else 0
    if not PN_DIR.is_dir():
        print("PROVINCE NAME CHECK: no common/province_names directory")
        return 0
    failures = audit(EU4_DIR)
    files = sorted(PN_DIR.glob("*.txt"))
    total = sum(len(parse(p)[0]) for p in files)
    if failures:
        print("Province name contract failures:")
        for f in failures:
            print(f"  {f}")
        return 1
    if EU4_DIR:
        print("PROVINCE NAME CHECK: PASS (%d files, %d names; target ids, areas, "
              "encoding, period, layering and transition continuity hold)" % (len(files), total))
    else:
        print("PROVINCE NAME CHECK: PASS (%d files, %d names; mod-only encoding, "
              "uniqueness, period, layering and transition continuity)" % (len(files), total))
        print("SKIP: target 1.37 map and vanilla filename collisions remain unverified")
        if DONOR_DIR:
            defn, area_of, _ = load_map(DONOR_DIR)
            ids = {pid for p in files for pid, _, _ in parse(p)[0] if pid is not None}
            matched = sum(pid in defn and pid in area_of for pid in ids)
            print(f"DONOR ONLY: {matched}/{len(ids)} distinct ids are land in EU4 "
                  f"{vanilla_version(DONOR_DIR) or 'unknown'}; this is not target validation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
