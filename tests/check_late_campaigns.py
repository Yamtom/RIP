"""Source contracts for the Polesian, port, tsardom and daughter-state campaigns."""

import re

from check_donor_mission_ports import parse_series_in_file
from clausewitz_testlib import keyed_blocks, named_block, normalized, read, vanilla_root


MISSIONS = {
    "Polesia_Missions": {"RPS": 11, "TRV": 11},
    "Odesa_Missions": {"ODS": 8},
    "Wedge_Missions": {"ZLK": 6, "SRK": 6},
    "zzzz_Ruthenian_Tsardom_Missions": {"RUT": 6},
}
MODIFIERS = (
    read("common/event_modifiers/RIP_polesia_mission_modifiers.txt")
    + read("common/event_modifiers/RIP_late_campaign_modifiers.txt")
)
LANGUAGES = ("english", "french", "german", "spanish")
EVENTS = read("events/RIP_shared_belarus_PolesianRights.txt")


def loc_keys(language):
    prefix = "localisation" if language == "english" else "localisation/replace"
    source = read(f"{prefix}/RIP_shared_ruthenian_late_campaigns_l_{language}.yml")
    return set(re.findall(r'^ ([\w.]+):0 ".+"$', source, re.M))


def check_layout():
    keys = set()
    for filename, counts in MISSIONS.items():
        source = f"missions/{filename}.txt"
        text = read(source)
        series = parse_series_in_file(source)
        for tag, count in counts.items():
            cells = set()
            for name, slot, potential, missions in series:
                if tag not in re.findall(r"\btag = (\w+)", potential):
                    continue
                assert "NOT = { map_setup = map_setup_random }" in potential, name
                previous = []
                first_row = {1: 12, 5: 15}[slot] if tag == "RUT" else 1
                for index, (mission, row, requires) in enumerate(missions, 1):
                    assert row == first_row + index - 1 and requires == previous, mission
                    assert (slot, row) not in cells, (tag, slot, row)
                    previous = [mission]
                    cells.add((slot, row))
                    body = named_block(text, mission)
                    for modifier in re.findall(r"add_(?:country|province)_modifier = \{ name = (\w+)", body):
                        assert named_block(MODIFIERS, modifier), modifier
                        keys.update((modifier, "desc_" + modifier))
                    keys.update((mission + "_title", mission + "_desc"))
            assert len(cells) == count, (tag, len(cells), count)
    return keys


def check_choices():
    source = read("missions/Polesia_Missions.txt")
    event_blocks = dict((re.search(r"\bid = ([\w.]+)", body)[1], body)
                        for _, body in keyed_blocks(EVENTS, "country_event"))
    for ident, tag, entry, finale, flags in (
        (1, "TRV", "trv_see_nomination", "trv_see_settlement", ("rip_trv_see_elected", "rip_trv_see_named")),
        (2, "RPS", "rps_volok_survey", "rps_forest_statute", ("rip_rps_survey", "rip_rps_custom")),
    ):
        event_id = f"rip_pls_rights.{ident}"
        event = event_blocks[event_id]
        assert "is_triggered_only = yes" in event and f"tag = {tag}" in named_block(event, "trigger")
        assert f"country_event = {{ id = {event_id} }}" in named_block(source, entry)
        options = [body for _, body in keyed_blocks(event, "option")]
        assert len(options) == len(flags)
        for option, flag in zip(options, flags):
            assert f"set_country_flag = {flag}" in option, (event_id, flag)
            assert f"has_country_flag = {flag}" in named_block(source, finale), (finale, flag)
            assert f"NOT = {{ has_country_flag = {flag} }}" in named_block(event, "trigger")
    basin = named_block(source, "pls_pripyat_basin")
    assert "add_claim = ROOT" in basin and "add_permanent_claim" not in basin
    vanilla = vanilla_root()
    if vanilla:
        areas = (vanilla / "map/area.txt").read_text(encoding="latin-1")
        assert re.findall(r"\b\d{3,}\b", named_block(areas, "minsk_area")) == ["276", "4115", "4242", "4544"]
    return {f"{event_id}.{suffix}" for event_id in event_blocks for suffix in ("t", "d", "a", "b")}


def check_national_ideas():
    keys = set()
    groups = read("common/ideas/zzz_RIP_group_ideas.txt")
    for tag in ("ODS", "RUT", "ZLK", "SRK"):
        name = f"rip_{tag}_ideas"
        ideas = named_block(read(f"common/ideas/01_{tag.lower()}_ideas.txt"), name)
        assert normalized(named_block(ideas, "trigger")) == f"trigger = {{ tag = {tag} }}"
        for fallback in ("ruthenian_ideas", "cossack_ideas"):
            assert f"NOT = {{ tag = {tag} }}" in named_block(groups, fallback)
        idea_ids = re.findall(rf"(?m)^\s*(rip_{tag.lower()}_idea_\w+) = \{{", ideas)
        assert len(idea_ids) == 7 == len(set(idea_ids)), tag
        keys.update((name, name + "_start", name + "_bonus"))
        for idea in idea_ids:
            keys.update((idea, idea + "_desc"))
    return keys


def check_entry_points():
    trigger_file = read("common/scripted_triggers/rip_diaspora_triggers.txt")
    metropole = named_block(trigger_file, "rip_diaspora_metropole")
    tree = read("missions/zzzzzzz_RuthenianDiaspora_Missions.txt")
    assert tree.count("rip_diaspora_metropole = yes") == 35
    diaspora_events = read("events/RIP_shared_ruthenian_RuthenianDiaspora.txt")
    for tag, zone in (("ZLK", "rip_green_wedge_province"), ("SRK", "rip_grey_wedge_province")):
        assert f"NOT = {{ tag = {tag} }}" in metropole
        assert sum("swap_non_generic_missions = yes" in body for _, body in keyed_blocks(diaspora_events, tag)) == 2
        source = read("missions/Wedge_Missions.txt")
        missions = parse_series_in_file("missions/Wedge_Missions.txt")
        assert all(zone in named_block(source, mission)
                   for _, _, potential, series in missions if f"tag = {tag}" in potential
                   for mission, _, _ in series if mission.endswith(("homes", "charter", "routes", "neighbors")))

    for filename in ("Kyiv_Shared_Missions", "Kyiv_Successors_Missions"):
        series = parse_series_in_file(f"missions/{filename}.txt")
        ukr = {mission for _, _, potential, rows in series if "tag = UKR" in potential for mission, _, _ in rows}
        rut = {mission for _, _, potential, rows in series if "tag = RUT" in potential for mission, _, _ in rows}
        assert ukr == rut and rut, filename
    inherited = [
        item
        for filename in ("Kyiv_Shared_Missions", "Kyiv_Successors_Missions")
        for item in parse_series_in_file(f"missions/{filename}.txt")
        if "tag = RUT" in item[2]
    ]
    for name, slot, potential, missions in parse_series_in_file("missions/zzzz_Ruthenian_Tsardom_Missions.txt"):
        assert "tag = RUT" in potential
        previous_rows = [row for _, other_slot, _, rows in inherited if other_slot == slot
                         for _, row, _ in rows]
        assert previous_rows and min(row for _, row, _ in missions) > max(previous_rows), name
    change = named_block(read("decisions/RIP_StateSymbolsDecisions.txt"), "adopt_the_trident")
    assert all(token in change for token in ("tag = UKR", "NOT = { exists = RUT }", "change_tag = RUT",
                                            "add_government_reform = rip_rut_tsardom_reform", "id = ideagroups.1"))
    precursor = named_block(read("decisions/RuthenianNation.txt"), "ruthenian_nation")
    assert "NOT = { exists = RUT }" in named_block(precursor, "potential")
    reform = named_block(read("common/government_reforms/RIP_RUT_government_reforms.txt"), "rip_rut_tsardom_reform")
    assert "tag = RUT" in named_block(reform, "potential") and "fixed_rank = 3" in reform
    assert read("common/governments/00_governments.txt").count("rip_rut_tsardom_reform") == 2
    assert "add_government_reform = rip_rut_tsardom_reform" in read("history/countries/RUT - Ruthenian Tsardom.txt")
    for path in ("decisions/OdesaGovernmentDecisions.txt", "events/RIP_ODS_OdesaRepublic.txt"):
        source = read(path)
        assert "add_government_reform = odesa_trade_republic_reform" in source and "swap_non_generic_missions = yes" in source


def main():
    keys = check_layout() | check_choices() | check_national_ideas()
    keys.update(("rip_rut_tsardom_reform", "rip_rut_tsardom_reform_desc"))
    keys.update(("rip_trv_see_chosen_tt", "rip_rps_forest_rights_chosen_tt", "rip_rut_proclaimed_empire_tt"))
    for language in LANGUAGES:
        assert not keys - loc_keys(language), (language, sorted(keys - loc_keys(language)))
    check_entry_points()
    print("LATE CAMPAIGNS PASS: six reachable tag routes, 40 new missions, four idea sets, two choice events; static only")


if __name__ == "__main__":
    main()
