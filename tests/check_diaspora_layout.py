"""Model diaspora placement and arrow routing over actual national mission trees.

The simulation follows EU4's per-column stacking; it is not an in-game check.
"""
from __future__ import annotations

from collections import defaultdict
import re
import sys

from check_donor_mission_ports import parse_series_in_file
from check_kyiv_mission_layout import collect_tag_grid
from check_religion_settlement import parse
import check_zaz_mission_layout as zaz
from clausewitz_testlib import ROOT, named_block, read, vanilla_root

DIASPORA = "missions/zzzzzzz_RuthenianDiaspora_Missions.txt"
LAYOUTS = {
    "regular": ("", 19),
    "short": ("_kyiv", 10),
    "medium": ("_mid", 15),
    "compact": ("_compact", 5),
    "deep": ("_deep", 24),
}
PAIRS = (
    ("rip_colonize_canada", "rip_colonize_canada_settlers"),
    ("rip_diaspora_usa", "rip_diaspora_usa_settlers"),
    ("rip_diaspora_south_america", "rip_diaspora_south_america_settlers"),
    ("rip_diaspora_australia", "rip_diaspora_australia_settlers"),
    ("rip_grey_wedge", "rip_grey_wedge_settlers"),
    ("rip_green_wedge", "rip_green_wedge_settlers"),
)
TRIGGERS = read("common/scripted_triggers/rip_diaspora_triggers.txt")


def profile(tag: str, *, zaz_origin: bool = False, prl_origin: bool = False, course: bool = False) -> str:
    definitions = {
        name: dict(parse(named_block(TRIGGERS, f"rip_diaspora_{name}_tree")))[f"rip_diaspora_{name}_tree"]
        for name in ("compact", "short", "medium", "regular")
    }

    def gate(items, mode="AND"):
        values = []
        for key, value in items:
            if key in ("AND", "OR"):
                result = gate(value, key)
            elif key == "NOT":
                result = not gate(value)
            elif key == "tag":
                result = tag == value
            elif key == "zaz_has_legacy_missions":
                result = tag == "ZAZ" or (tag == "HET" and zaz_origin)
            elif key == "prl_has_legacy_missions":
                result = tag == "PRL" or (tag == "HET" and prl_origin)
            elif key == "zaz_rada_course_open":
                result = not course
            else:
                raise AssertionError(f"Unknown profile trigger: {key}")
            values.append(result)
        return any(values) if mode == "OR" else all(values)

    matches = [name for name, items in definitions.items() if gate(items)]
    assert len(matches) <= 1, (tag, zaz_origin, prl_origin, course, matches)
    return matches[0] if matches else "deep"


def collect(files, accepts):
    rows = []
    for filename in sorted(files, key=str.lower):
        for name, slot, potential, missions in parse_series_in_file(f"missions/{filename}"):
            if accepts(filename, name, potential):
                rows.append((name, slot, missions))
    return rows


def stack(series, grid=None):
    grid = dict(grid or {})
    cursor = defaultdict(int)
    for slot, row in grid:
        cursor[slot] = max(cursor[slot], row)
    placed = {}
    shifted = []
    for series_name, slot, missions in series:
        for name, declared, required in missions:
            row = max(cursor[slot] + 1, declared)
            if row != declared:
                shifted.append((series_name, name, declared, row))
            cursor[slot] = row
            assert (slot, row) not in grid, (name, grid.get((slot, row)))
            grid[slot, row] = name
            placed[name] = (slot, row, required)
    return placed, grid, shifted


def selected_variants():
    variants = defaultdict(list)
    for name, slot, potential, missions in parse_series_in_file(DIASPORA):
        match = re.search(r"\bhas_country_flag = rip_diaspora_layout_(\w+)", potential)
        assert match, name
        layout = match.group(1)
        assert "has_country_flag = rip_diaspora_unlocked" in potential
        assert "rip_diaspora_metropole = yes" in potential and "government_rank = 2" in potential
        variants[layout].append((name, slot, missions))
    assert set(variants) == set(LAYOUTS)
    assert all(len(series) == 7 for series in variants.values())
    return variants


def check_arrows(placed, grid):
    for mission, (_, row, required) in placed.items():
        for parent in required:
            assert parent in placed, (mission, "missing parent", parent)
            parent_slot, parent_row, _ = placed[parent]
            assert parent_row < row, (parent, mission, parent_row, row)
            behind = [grid[parent_slot, y] for y in range(parent_row + 1, row)
                      if (parent_slot, y) in grid]
            assert not behind, (parent, mission, "arrow hidden behind", behind)


def check_variant_geometry(variants):
    text = read(DIASPORA)
    canonical = {}
    for layout, (suffix, root_row) in LAYOUTS.items():
        placed, grid, shifted = stack(variants[layout])
        assert not shifted, (layout, shifted)
        assert len(placed) == len(grid) == 15
        root = "rip_diaspora_root" + suffix
        assert placed[root] == (3, root_row, [])
        assert placed["rip_diaspora_of_rus" + suffix][:2] == (3, root_row + 7)
        assert placed["rip_lysianskyi_circumnavigation" + suffix][:2] == (3, root_row + 1)
        for offset, (direct, settlers) in enumerate(PAIRS, 1):
            assert placed[direct + suffix][:2] == (2, root_row + offset)
            assert placed[settlers + suffix][:2] == (4, root_row + offset)
        check_arrows(placed, grid)
        expected_required = {
            "rip_diaspora_root" + suffix: [],
            "rip_lysianskyi_circumnavigation" + suffix: [root],
            "rip_diaspora_of_rus" + suffix: [],
            "rip_colonize_canada" + suffix: [root],
            "rip_diaspora_usa" + suffix: ["rip_colonize_canada" + suffix],
            "rip_diaspora_south_america" + suffix: ["rip_diaspora_usa" + suffix],
            "rip_diaspora_australia" + suffix: ["rip_diaspora_south_america" + suffix],
            "rip_grey_wedge" + suffix: [],
            "rip_green_wedge" + suffix: ["rip_grey_wedge" + suffix],
            "rip_colonize_canada_settlers" + suffix: [root],
            "rip_diaspora_usa_settlers" + suffix: ["rip_colonize_canada_settlers" + suffix],
            "rip_diaspora_south_america_settlers" + suffix: ["rip_diaspora_usa_settlers" + suffix],
            "rip_diaspora_australia_settlers" + suffix: ["rip_diaspora_south_america_settlers" + suffix],
            "rip_grey_wedge_settlers" + suffix: [],
            "rip_green_wedge_settlers" + suffix: ["rip_grey_wedge_settlers" + suffix],
        }
        for mission, (_, _, required) in placed.items():
            assert required == expected_required[mission], (layout, mission, required)
            base = mission.removesuffix(suffix) if suffix else mission
            block = named_block(text, mission).replace(suffix, "") if suffix else named_block(text, mission)
            block = re.sub(r"\bposition = \d+", "position = N", block)
            normalized = re.sub(r"\s+", " ", block).strip()
            if not suffix:
                canonical[base] = normalized
            else:
                assert normalized == canonical[base], (layout, mission, "different mechanics")


def check_national_case(label, tag, series, variants, **state):
    _, national_grid, _ = stack(series)
    layout = profile(tag, **state)
    placed, grid, shifted = stack(variants[layout], national_grid)
    assert not shifted, (label, layout, shifted)
    check_arrows(placed, grid)
    _, root = LAYOUTS[layout]
    tails = [row for slot, row in national_grid if slot in (2, 3, 4)]
    last = max(tails, default=0)
    assert root > last, (label, root, tails)
    if layout == "compact":
        assert root - last <= 2, (label, root, last)


def national_cases(variants):
    for tag in ("KIE", "KRU", "UKR"):
        placed, grid, _, failures = collect_tag_grid(tag)
        assert not failures, (tag, failures)
        layout = profile(tag)
        diaspora, full_grid, shifted = stack(variants[layout], grid)
        assert not shifted, (tag, shifted)
        check_arrows(diaspora, full_grid)
    _, grid, _, failures = collect_tag_grid("UKR")
    assert not failures
    diaspora, full_grid, shifted = stack(variants[profile("RUT")], grid)
    assert not shifted, ("RUT", shifted)
    check_arrows(diaspora, full_grid)

    for tag, filename in (
        ("ODS", "Odesa_Missions.txt"),
        ("RPS", "Polesia_Missions.txt"),
        ("TRV", "Polesia_Missions.txt"),
        ("BLR", "Belarus_Missions.txt"),
        ("VTB", "Belarus_Missions.txt"),
        ("MSK", "Belarus_Missions.txt"),
        ("MSL", "Belarus_Missions.txt"),
        ("PLT", "PLT_Polotsk_Missions.txt"),
        ("PDL", "Podillia_Missions.txt"),
        ("PRL", "Pereiaslav_Missions.txt"),
        ("KUY", "Kuyaba_Missions.txt"),
        ("SMY", "Sloboda_Missions.txt"),
        ("KHK", "Sloboda_Missions.txt"),
        ("OKH", "Sloboda_Missions.txt"),
        ("IZM", "Sloboda_Missions.txt"),
    ):
        series = collect([filename], lambda _, name, potential: (
            f"tag = {tag}" in potential or (tag == "PRL" and "prl_has_legacy_missions = yes" in potential)
        ))
        assert series, tag
        check_national_case(tag, tag, series, variants)

    for branch in ("placeholder", "diplomatic", "frontier"):
        def chr_series(_, name, potential):
            choices = {
                "chr_missions_2_branch_placeholder": "placeholder",
                "chr_missions_2_diplomatic": "diplomatic",
                "chr_missions_2_frontier": "frontier",
            }
            return name not in choices or choices[name] == branch
        check_national_case(f"CHR {branch}", "CHR", collect(["Chernihiv_Missions.txt"], chr_series), variants)

    for branch in ("branch", "ruthenian", "rusyn", "uhro_rusyn"):
        def uzh_series(_, name, potential):
            choices = {f"UZH_missions_3_{choice}": choice for choice in
                       ("branch", "ruthenian", "rusyn", "uhro_rusyn")}
            return name not in choices or choices[name] == branch
        check_national_case(f"UZH {branch}", "UZH", collect(["Zakarpatta_Missions.txt"], uzh_series), variants)

    west = ["Volhynia_Common_Missions.txt", "Volhynia_Conquest_Missions.txt",
            "Volhynia_Heritage_Missions.txt", "Volhynia_Missions.txt",
            "zzz_VOL_VLN_Legacy_Transition.txt"]
    def hlc_series(_, name, potential):
        return any(gate in potential for gate in (
            "west_ukraine_shared_starter", "west_ukraine_hlc_vol_starter",
            "west_ukraine_hlc_heritage_missions",
        ))
    check_national_case("HLC", "HLC", collect(west, hlc_series), variants)
    for halych_exists in (False, True):
        def vln_series(_, name, potential):
            if "west_ukraine_shared_starter" in potential:
                return not halych_exists
            if "west_ukraine_vln_alt_paths" in potential or "west_ukraine_vln_heritage_missions" in potential:
                return True
            return "tag = VLN" in potential and halych_exists
        check_national_case(f"VLN HLC exists={halych_exists}", "VLN", collect(west, vln_series), variants)

    for origin in ("HLC", "VLN"):
        for branch in ("austrian", "constitutional"):
            def vol_series(_, name, potential):
                if "west_ukraine_vln_alt_paths" in potential:
                    return origin == "VLN"
                if "west_ukraine_austrian_path" in potential:
                    return branch == "austrian"
                if "west_ukraine_constitutional_path" in potential:
                    return branch == "constitutional"
                return ("tag = VOL" in potential
                        or "west_ukraine_shared_starter" in potential
                        or "west_ukraine_hlc_vol_starter" in potential
                        or "west_ukraine_hlc_heritage_missions" in potential
                        or "west_ukraine_vln_heritage_missions" in potential)
            check_national_case(f"VOL {origin} {branch}", "VOL", collect(west, vol_series), variants)

    het = collect(["zzz_Hetmanate_Missions.txt"], lambda *_: True)
    native = collect(["zzzz_Hetmanate_Compact.txt"], lambda _, name, p: name.startswith("het_missions_native_"))
    successor = collect(["zzzz_Hetmanate_Compact.txt"], lambda _, name, p: name.startswith("het_missions_prl_"))
    check_national_case("HET standalone", "HET", native, variants)
    prl = collect(["Pereiaslav_Missions.txt"], lambda *_: True)
    check_national_case("HET from PRL", "HET", prl + successor, variants, prl_origin=True)
    for label, flags in zaz.states().items():
        zseries = [(name, slot, missions) for name, slot, potential, missions in zaz.parse()
                   if zaz.holds(potential, flags)]
        check_national_case(f"ZAZ {label}", "ZAZ", zseries, variants, course=bool(flags))
        inherited = [(name, slot, missions) for name, slot, potential, missions in zaz.parse()
                     if "tag = ZAZ" not in potential and zaz.holds(potential, flags)]
        check_national_case(f"HET from ZAZ {label}", "HET", inherited + het, variants,
                            zaz_origin=True, course=bool(flags))
        check_national_case(f"HET from both lineages {label}", "HET", prl + inherited + het, variants,
                            zaz_origin=True, prl_origin=True, course=bool(flags))


def foreign_cases(variants):
    if vanilla_root() is None:
        print("SKIP: foreign-tree profiles need installed EU4")
        return
    sys.path.insert(0, str(ROOT / "tests" / "dev_tools"))
    import mission_grid

    files = {name: text for name, text in mission_grid.load_files(False).items()
             if name != DIASPORA.split("/")[-1]}
    series = {name: mission_grid.series_of(text) for name, text in files.items()}
    all_dlcs = {name for text in files.values() for name in re.findall(r'has_dlc = "([^"]+)"', text)}
    for tag in ("LIT", "POL", "PLC", "MOS", "RUS", "HAB", "TUR", "FRA", "NED"):
        for dlcs in (set(), all_dlcs):
            context = mission_grid.Context(tag, dlcs)
            active = []
            for filename in sorted(series, key=str.lower):
                for name, slot, generic, potential, missions in series[filename]:
                    if context.evaluate(potential):
                        active.append((name, slot, generic, missions))
            national_slots = {slot for _, slot, generic, _ in active if generic != "yes"}
            native = [(name, slot, missions) for name, slot, generic, missions in active
                      if generic != "yes" or slot not in national_slots]
            check_national_case(f"{tag} DLC={bool(dlcs)}", tag, native, variants)


def check_localisation(variants):
    for language in ("english", "french", "german", "spanish"):
        if language == "english":
            paths = [ROOT / "localisation" / "RIP_shared_ruthenian_expeditions_l_english.yml"]
            paths += [ROOT / "localisation" / "RIP_shared_ruthenian_diaspora_layout_l_english.yml"]
        else:
            paths = [ROOT / "localisation" / "replace" / f"RIP_shared_ruthenian_content_l_{language}.yml"]
            paths += [ROOT / "localisation" / "replace" / f"RIP_shared_ruthenian_diaspora_layout_l_{language}.yml"]
        entries = {}
        for path in paths:
            entries.update(dict(re.findall(r'^ ([\w.]+):\d+ "(.*)"$',
                                           path.read_text(encoding="utf-8-sig"), re.M)))
        for layout, (suffix, _) in LAYOUTS.items():
            if not suffix:
                continue
            for _, _, missions in variants[layout]:
                for mission, _, _ in missions:
                    base = mission.removesuffix(suffix)
                    for part in ("title", "desc"):
                        val = entries[f"{mission}_{part}"]
                        assert val and "$" not in val, (language, mission, part, val)
                        assert val == entries[f"{base}_{part}"], (language, mission, part)


def main():
    last = max((path.name for path in (ROOT / "missions").glob("*.txt")), key=str.lower)
    assert last == DIASPORA.split("/")[-1], f"Diaspora loads before {last}"
    variants = selected_variants()
    check_variant_geometry(variants)
    national_cases(variants)
    foreign_cases(variants)
    check_localisation(variants)
    assert "has_country_flag = rip_diaspora_of_rus_completed_flag" in read("decisions/RIP_StateSymbolsDecisions.txt")
    print("DIASPORA LAYOUT PASS: five aligned variants, visible arrows and national/lineage scenarios (static only)")


if __name__ == "__main__":
    main()
