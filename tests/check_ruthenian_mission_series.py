"""Static mission contracts for Ruthenian additions to Russia, the minors, the Tatars and Austria."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from check_vanilla_mission_sync import dump, parse
from clausewitz_testlib import ROOT, read, vanilla_root

NEW_FILE = "zzzz_Ruthenian_Contacts_Horde_Habsburg.txt"
LATEST_NEW_ROW = 11  # the lowest row the later-loading series must clear (classic Austrian row 11; the Tatar WoC missions sit inside WoC_Tatar_Missions.txt)
# Vanilla files that fill column 5 for Tatar or Habsburg tags (measured on 1.37.5 with the check below).
KNOWN_COLUMN_FILES = ("zzz_WoC_Shared_Horde_Missions.txt", "WoC_Austrian_Missions.txt", "WoC_Tatar_Missions.txt")
TATAR_TAGS = ("GOL", "CRI", "NOG", "KAZ", "SHY", "GLH", "SIB", "BSH", "AST", "QAS", "KZH", "CHG", "KAS")
TAGS = TATAR_TAGS + ("HAB", "AUH")
TAG_HELPERS = ("is_tatar_nation", "was_tatar_nation", "is_mongol_nation", "is_moghulistan_nation")

MISSION_KEYS = {
    "rip_rus_kyiv_metropolia": ("localisation/RIP_MOS_RUS_realm_l_english.yml", "replace"),
    "tr_rip_ruthenian_charters": ("localisation/RIP_MOS_RUS_realm_l_english.yml", "replace"),
    "rip_tat_ruthenian_yarlyks": ("localisation/RIP_shared_ruthenian_contacts_l_english.yml", "contacts"),
    "rip_hab_galician_ruthenians_classic": ("localisation/RIP_shared_ruthenian_contacts_l_english.yml", "contacts"),
    "rip_hab_galician_ruthenians": ("localisation/RIP_shared_ruthenian_contacts_l_english.yml", "contacts"),
    "rip_hab_galician_envoys": ("localisation/RIP_shared_ruthenian_contacts_l_english.yml", "contacts"),
    "rip_hab_galician_envoys_classic": ("localisation/RIP_shared_ruthenian_contacts_l_english.yml", "contacts"),
}
MODIFIERS = {
    "rip_rus_kyivan_clergy": "common/event_modifiers/RIP_ruthenian_contacts_modifiers.txt",
    "rip_tat_ruthenian_tribute": "common/event_modifiers/RIP_ruthenian_contacts_modifiers.txt",
    "rip_hab_ruthenian_clergy": "common/event_modifiers/RIP_ruthenian_contacts_modifiers.txt",
    "rip_hab_galician_envoys": "common/event_modifiers/RIP_ruthenian_contacts_modifiers.txt",
    "tr_rip_ruthenian_charters": "common/event_modifiers/RIP_TR_minors_modifiers.txt",
}


def series_list(text: str):
    """[(series, slot, generic, potential_dump, {mission: (position, required, body)})] for one file."""
    result = []
    for name, body in parse(text):
        if not isinstance(body, list):
            continue
        slot = generic = potential = None
        missions = {}
        for key, value in body:
            if key == "slot":
                slot = int(value)
            elif key == "generic":
                generic = value
            elif key == "potential":
                potential = dump(value)
            elif isinstance(value, list) and any(k in ("icon", "position") for k, _ in value):
                position = next((int(v) for k, v in value if k == "position"), None)
                required = next((dump(v) for k, v in value if k == "required_missions"), "")
                missions[key] = (position, required, dump(value))
        result.append((name, slot, generic, potential or "", missions))
    return result


def applies(potential: str) -> bool:
    """Could a Tatar or Habsburg country satisfy this potential? Over-approximates on purpose."""
    return any(re.search(rf"\btag = {tag}\b|\bwas_tag = {tag}\b", potential) for tag in TAGS) or any(
        helper in potential for helper in TAG_HELPERS)


def column_files() -> dict[str, str]:
    """Every mission file that loads: vanilla ones, then the mod's, mod names replacing vanilla names."""
    files: dict[str, str] = {}
    root = vanilla_root()
    if root is not None:
        for path in (root / "missions").glob("*.txt"):
            files[path.name] = path.read_text(encoding="utf-8-sig", errors="replace")
    for path in (ROOT / "missions").glob("*.txt"):
        files[path.name] = path.read_text(encoding="utf-8-sig")
    return files


def load_order_problems(new_name: str, files: dict[str, str], known: tuple[str, ...]) -> list[str]:
    problems = []
    mine = new_name.lower()
    for name in known:
        if name.lower() > mine:
            problems.append(f"{new_name} sorts before {name}, which fills the same column and would be pushed down")
    for name, text in files.items():
        if name == new_name:
            continue
        for series, slot, generic, potential, missions in series_list(text):
            if slot != 5 or generic == "yes" or not missions or not applies(potential):
                continue
            # A series that loads after the new file only stacks below it, which is harmless as long as
            # its declared rows start under the new missions; one that starts higher would sit above them.
            lowest = min((position for position, _, _ in missions.values() if position), default=0)
            classic_tatar = ('NOT = { has_dlc = "Winds of Change" }' in potential
                             and not re.search(r"\b(?:was_)?tag = (HAB|AUH)\b", potential))
            tail = 6 if classic_tatar else LATEST_NEW_ROW
            if name.lower() > mine and lowest <= tail:
                problems.append(f"{name}/{series} fills column 5 for Tatar or Habsburg tags, loads after {new_name} "
                                f"and starts at row {lowest}, not below row {tail}")
    return problems


def tallest_row(files: dict[str, str], new_name: str, tags: tuple[str, ...], helpers: tuple[str, ...]) -> int:
    """Highest declared row of any vanilla or mod column-5 series that a country of this family can see."""
    rows = [0]
    for name, text in files.items():
        if name == new_name or name.lower() > new_name.lower():
            continue  # only series that load before the new file can push it down
        for series, slot, generic, potential, missions in series_list(text):
            if slot != 5 or generic == "yes":
                continue
            hit = any(re.search(rf"\b(?:was_)?tag = {tag}\b", potential) for tag in tags) or any(
                helper in potential for helper in helpers)
            if hit:
                rows += [position for position, _, _ in missions.values() if position]
    return max(rows)


def new_file_problems(text: str, files: dict[str, str], known: tuple[str, ...]) -> list[str]:
    problems = []
    series = {name: (slot, potential, missions) for name, slot, _, potential, missions in series_list(text)}
    # series -> (its missions with their rows, the parent of the first one, tags, helpers, measure against the tallest variant)
    expected = {
        "rip_horde_ruthenian_contacts_classic": ({"rip_tat_ruthenian_yarlyks_classic": 5, "rip_tatar_dnieper_tribute_classic": 6},
                                                 "tatar_yoke_mission", TATAR_TAGS, TAG_HELPERS, False),
        "rip_austrian_ruthenian_contacts_classic": ({"rip_hab_galician_envoys_classic": 11, "rip_hab_galician_ruthenians_classic": 12}, "",
                                                    ("HAB",), (), False),
    }
    if set(series) != set(expected):
        problems.append(f"expected series {sorted(expected)}, found {sorted(series)}")
    for name, (rows, parent, tags, helpers, measure) in expected.items():
        if name not in series:
            continue
        slot, potential, missions = series[name]
        if slot != 5:
            problems.append(f"{name}: column {slot}, expected 5")
        if list(missions) != list(rows):
            problems.append(f"{name}: expected exactly the missions {list(rows)}, found {list(missions)}")
            continue
        previous = None
        for mission, row in rows.items():
            position, required, body = missions[mission]
            if position != row:
                problems.append(f"{mission}: row {position}, expected {row}")
            want = parent if previous is None else previous
            if required.strip() != want:
                problems.append(f"{mission}: required_missions {{ {required.strip()} }}, expected {{ {want} }}")
            if "add_country_modifier" not in body and mission.startswith(("rip_tat_ruthenian_yarlyks", "rip_hab")):
                problems.append(f"{mission}: no reward modifier")
            if "rip_diaspora_eligible_culture" not in body:
                problems.append(f"{mission}: no Ruthenian culture gate")
            previous = mission
        if name.startswith("rip_austrian"):
            dlc = 'has_dlc = "Winds of Change"'
            if dlc not in potential or (f"NOT = {{ {dlc} }}" in potential) != name.endswith("_classic"):
                problems.append(f"{name}: DLC eligibility must match its parent")
        if "map_setup = map_setup_random" not in potential:
            problems.append(f"{name}: potential must keep NOT map_setup_random")
        top = tallest_row(files, NEW_FILE, tags, helpers)
        first, row = next(iter(rows.items()))
        if measure and top and row <= top:
            problems.append(f"{first}: row {row} does not clear the tallest vanilla variant (row {top})")
    classic = series.get("rip_horde_ruthenian_contacts_classic", (0, "", 0))[1]
    if 'NOT = { has_dlc = "Winds of Change" }' not in classic or "tag = KAS" not in classic:
        problems.append("Tatar classic series: potential must be the older tree's tag list without Winds of Change")
    austrian = series.get("rip_austrian_ruthenian_contacts_classic", (0, "", 0))[1]
    if not re.search(r"(?<!\w)tag = HAB\b", austrian):
        problems.append("Classic Austrian series must cover HAB")
    _, _, classic_missions = series.get("rip_austrian_ruthenian_contacts_classic", (0, "", {}))
    if "mission_completed = partition_poland" not in classic_missions.get("rip_hab_galician_ruthenians_classic", (0, "", ""))[2]:
        problems.append("Classic Austrian mission must require the conquest of Galicia")
    return problems


def woc_tatar_problems(patched: str, vanilla: str) -> list[str]:
    """The Winds of Change Tatar missions live inside the full-file WoC_Tatar_Missions.txt override."""
    problems = []
    found = {m: (s, series_slot, p, r, b) for s, series_slot, _, _, ms in series_list(patched)
             for m, (p, r, b) in ms.items() if m in ("rip_tat_ruthenian_yarlyks", "rip_tatar_dnieper_tribute")}
    want = {"rip_tat_ruthenian_yarlyks": ("woc_tatars_3", 3, 4, "tatars_strengthen_raids"),
            "rip_tatar_dnieper_tribute": ("woc_tatars_1", 1, 5, "rip_tat_ruthenian_yarlyks")}
    for mission, (series, slot, position, parent) in want.items():
        if mission not in found:
            problems.append(f"WoC_Tatar_Missions.txt: {mission} missing")
            continue
        got_series, got_slot, got_position, required, body = found[mission]
        if (got_series, got_slot, got_position) != (series, slot, position):
            problems.append(f"{mission}: {got_series} column {got_slot} row {got_position}, expected {series} column {slot} row {position}")
        if required.strip() != parent:
            problems.append(f"{mission}: required_missions {{ {required.strip()} }}, expected {{ {parent} }}")
        if "rip_diaspora_eligible_culture" not in body:
            problems.append(f"{mission}: no Ruthenian culture gate")
    if "add_country_modifier" not in found.get("rip_tat_ruthenian_yarlyks", (0, 0, 0, 0, ""))[4]:
        problems.append("rip_tat_ruthenian_yarlyks: no reward modifier")
    # the rest of the file must stay vanilla
    stripped = patched
    for mission in want:
        a = stripped.find(f"\n\t{mission} = {{\n")
        if a < 0:
            continue
        a += 1
        e = stripped.index("\n\t}\n", a) + 4
        if stripped[e:e + 1] == "\n":
            e += 1
        stripped = stripped[:a] + stripped[e:]
    # Before 1521, AI Kazan receives frontier claims while Muscovy exists.
    # Compare the rest of the table with the installed game.
    frontier_reward = """if = {
				limit = { ai = yes tag = KAZ exists = MOS NOT = { is_year = 1521 } }
				give_claims = { area = galich_area }
				give_claims = { area = suzdal_area }
			}
			else = { give_claims = { region = russia_region } }"""
    stripped = stripped.replace("\r\n", "\n")
    mission = next((body for _, _, _, _, missions in series_list(stripped)
                    for key, (_, _, body) in missions.items()
                    if key == "tatars_seizing_nizhny_novgorod"), "")
    if stripped.count(frontier_reward) != 1 or " ".join(frontier_reward.split()) not in " ".join(mission.split()):
        problems.append("WoC_Tatar_Missions.txt: early Kazan claim gate missing from the Nizhny Novgorod reward")
    stripped = stripped.replace(frontier_reward, "give_claims = { region = russia_region }", 1)
    if parse(stripped) != parse(vanilla.replace("\r\n", "\n")):
        problems.append("WoC_Tatar_Missions.txt differs from vanilla beyond the two Ruthenian missions and the Kazan claim gate")
    return problems


def mutate_woc_yarlyks(text: str, old: str, new: str) -> str:
    """Change only the Yarlyks mission; the vanilla raid tree reuses similar fields."""
    start = text.index("\n\trip_tat_ruthenian_yarlyks = {")
    end = text.index("\n\ttatars_revenge_against_timur = {", start)
    block = text[start:end]
    if old not in block:
        raise AssertionError(f"Yarlyks block is missing {old!r}")
    return text[:start] + block.replace(old, new, 1) + text[end:]


def dom_problems(text: str) -> list[str]:
    problems = []
    found = [(s, m) for s, _, _, _, ms in series_list(text) for m in ms if m == "rip_rus_kyiv_metropolia"]
    if found != [("mos_rus_russian_consolidation", "rip_rus_kyiv_metropolia")]:
        return [f"rip_rus_kyiv_metropolia placement: {found}"]
    for series, slot, _, _, missions in series_list(text):
        if series == "mos_rus_russian_consolidation":
            position, required, body = missions["rip_rus_kyiv_metropolia"]
            if slot != 3 or position != 8:
                problems.append(f"Kyiv metropolia sits at column {slot} row {position}, expected 3 / 8")
            if required.strip() != "mos_rus_russian_patriarchate":
                problems.append("Kyiv metropolia must follow mos_rus_russian_patriarchate")
            for needle in ("province_id = 280", "280 = { country_or_non_sovereign_subject_holds = ROOT }",
                           "rip_faith_is_eastern_orthodox = yes", "rip_rus_kyivan_clergy",
                           "rip_diaspora_eligible_culture_province = yes"):
                if needle not in body:
                    problems.append(f"Kyiv metropolia lost: {needle}")
    cells = {}
    for series, slot, _, _, missions in series_list(text):
        if slot == 3 and not series.startswith("rus_"):
            for mission, (position, _, _) in missions.items():
                if cells.setdefault(position, mission) != mission:
                    problems.append(f"column 3 row {position}: {cells[position]} and {mission} collide")
    return problems


def loc_problems() -> list[str]:
    problems = []
    for mission, (english, kind) in MISSION_KEYS.items():
        keys = [f"{mission}_title", f"{mission}_desc"]
        modifier = mission if mission in MODIFIERS else None
        for key in keys:
            if not re.search(rf'(?m)^ {re.escape(key)}:\d* "', read(english)):
                problems.append(f"{english}: missing {key}")
        if kind == "contacts":
            for language in ("french", "german", "spanish"):
                text = read(f"localisation/RIP_shared_ruthenian_contacts_l_{language}.yml")
                for key in keys:
                    if not re.search(rf'(?m)^ {re.escape(key)}:\d* "', text):
                        problems.append(f"contacts {language}: missing {key}")
        else:
            for language in ("french", "german", "spanish"):
                text = read(f"localisation/replace/RIP_MOS_RUS_content_l_{language}.yml")
                for key in keys:
                    if not re.search(rf'(?m)^ {re.escape(key)}:\d* "', text):
                        problems.append(f"MOS_RUS {language}: missing {key}")
    for modifier, path in MODIFIERS.items():
        if not re.search(rf"(?m)^{re.escape(modifier)}\s*=\s*\{{", read(path)):
            problems.append(f"{path}: modifier {modifier} not defined")
        for name in (modifier, f"desc_{modifier}"):
            sources = ["localisation/RIP_MOS_RUS_realm_l_english.yml", "localisation/RIP_shared_ruthenian_contacts_l_english.yml"]
            if not any(re.search(rf'(?m)^ {re.escape(name)}:\d* "', read(s)) for s in sources):
                problems.append(f"modifier text missing: {name}")
    return problems


def self_test(new_text: str, dom_text: str, files: dict[str, str]) -> list[str]:
    """Return the damaged variants that were NOT caught."""
    missed = []

    def expect(label, problems):
        if not problems:
            missed.append(label)

    expect("file renamed to load before the vanilla horde files",
           load_order_problems("zzz_Ruthenian_Contacts_Horde_Habsburg.txt", files, KNOWN_COLUMN_FILES))
    expect("series moved to column 1", new_file_problems(new_text.replace("slot = 5", "slot = 1", 1), files, KNOWN_COLUMN_FILES))
    if vanilla_root() is not None:
        woc = read("missions/WoC_Tatar_Missions.txt")
        van = (vanilla_root() / "missions" / "WoC_Tatar_Missions.txt").read_text(encoding="utf-8-sig")
        expect("Yarlyks moved off row 4", woc_tatar_problems(
            mutate_woc_yarlyks(woc, "position = 4", "position = 9"), van))
        expect("Yarlyks loses its parent", woc_tatar_problems(
            mutate_woc_yarlyks(woc, "required_missions = { tatars_strengthen_raids }",
                               "required_missions = { }"), van))
        expect("Yarlyks remains gated by the late Ruthenia raid", woc_tatar_problems(
            mutate_woc_yarlyks(woc, "required_missions = { tatars_strengthen_raids }",
                               "required_missions = { tatars_raid_ruthenia }"), van))
        expect("vanilla Tatar mission edited", woc_tatar_problems(woc.replace("tatars_raid_ruthenia = {", "tatars_raid_ruthenia = {\n\t\tai_weight = 1", 1), van))
    expect("Austrian mission loses its parent", new_file_problems(
        new_text.replace("mission_completed = partition_poland", "always = yes"), files, KNOWN_COLUMN_FILES))
    expect("culture gate removed", new_file_problems(
        new_text.replace("rip_diaspora_eligible_culture_province = yes", "development = 1"), files, KNOWN_COLUMN_FILES))
    expect("HAB gate lost", new_file_problems(new_text.replace("tag = HAB", "tag = BOH", 1), files, KNOWN_COLUMN_FILES))
    expect("DOM mission moved onto the patriarchate row", dom_problems(dom_text.replace(
        "required_missions = { mos_rus_russian_patriarchate }\r\n\t\tposition = 8",
        "required_missions = { mos_rus_russian_patriarchate }\r\n\t\tposition = 7").replace(
        "required_missions = { mos_rus_russian_patriarchate }\n\t\tposition = 8",
        "required_missions = { mos_rus_russian_patriarchate }\n\t\tposition = 7")))
    expect("DOM mission loses Kyiv gate", dom_problems(dom_text.replace("280 = { country_or_non_sovereign_subject_holds = ROOT }", "always = yes", 1)))
    return missed


def main() -> int:
    new_text = read(f"missions/{NEW_FILE}")
    dom_text = read("missions/DOM_Russia_Missions.txt")
    files = column_files()
    problems = load_order_problems(NEW_FILE, files, KNOWN_COLUMN_FILES)
    problems += new_file_problems(new_text, files, KNOWN_COLUMN_FILES)
    problems += dom_problems(dom_text)
    problems += loc_problems()
    if vanilla_root() is not None:
        problems += woc_tatar_problems(read("missions/WoC_Tatar_Missions.txt"),
                                       (vanilla_root() / "missions" / "WoC_Tatar_Missions.txt").read_text(encoding="utf-8-sig"))
    for label in self_test(new_text, dom_text, files):
        problems.append(f"self-test: damaged variant not caught: {label}")
    if problems:
        print("RUTHENIAN MISSION SERIES FAILED:")
        for item in problems:
            print(" ", item)
        return 1
    measured = "with the installed 1.37.x" if vanilla_root() is not None else "from recorded file names only"
    print(f"RUTHENIAN MISSION SERIES PASS: 4 missions in 4 trees, load order proved {measured}, "
          "10 damaged variants caught")
    return 0


if __name__ == "__main__":
    sys.exit(main())
