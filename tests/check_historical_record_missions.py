"""Verify national ownership, dates, DLC twin ties, grid placement and event links for the historical record."""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "dev_tools"))

import mission_grid as mg  # noqa: E402
from check_donor_mission_ports import parse_series_in_file  # noqa: E402
from clausewitz_testlib import keyed_blocks, named_block, read, vanilla_root  # noqa: E402

path = "missions/zzzzzz_Historical_Record.txt"
missions = read(path)
events = read("events/RIP_shared_ruthenian_HistoricalRecord.txt")
expected = {
    "RUS": {"baturyn": 1708, "chortomlyk": 1709, "presses": 1720,
            "ladoga": 1721, "polubotok": 1723, "new_sich": 1775,
            "solovki": 1776, "serfdom": 1783},
    "PLC": {"solonytsia": 1596, "kodnia": 1768},
    "CRI": {"kyiv_captives": 1482},
    "TUR": {"ladyzhyn": 1674},
    "LIT": {"volhynian_expulsion": 1495},
}
expected_ties = {
    "rip_record_kyiv_captives": (5, 17, ["tatars_intercontinental_trade"]),
    "rip_record_kyiv_captives_classic": (5, 7, ["rip_tatar_dnieper_tribute_classic"]),
    "rip_record_ladyzhyn": (4, 18, ["rip_tur_podillian_eyalet"]),
    "rip_record_ladyzhyn_classic": (4, 11, ["rip_tur_podillian_eyalet_classic"]),
    "rip_record_volhynian_expulsion": (1, 9, ["rip_lit_kyiv_succession"]),
    "rip_record_volhynian_expulsion_classic": (1, 8, ["rip_lit_kyiv_succession_classic"]),
    "rip_record_solonytsia": (1, 18, ["pol_crown_ruthenian_integration"]),
    "rip_record_kodnia": (1, 19, ["rip_record_solonytsia"]),
    "rip_record_baturyn": (1, 20, ["rip_rus_ruthenian_press_rus"]),
    "rip_record_chortomlyk": (1, 21, ["rip_record_baturyn"]),
    "rip_record_new_sich": (1, 22, ["rip_record_chortomlyk"]),
    "rip_record_solovki": (1, 23, ["rip_record_new_sich"]),
    "rip_record_baturyn_classic": (1, 1, ["rip_rus_ruthenian_press_alt"]),
    "rip_record_chortomlyk_classic": (1, 2, ["rip_record_baturyn_classic"]),
    "rip_record_new_sich_classic": (1, 3, ["rip_record_chortomlyk_classic"]),
    "rip_record_solovki_classic": (1, 4, ["rip_record_new_sich_classic"]),
    "rip_record_presses": (5, 17, []),
    "rip_record_ladoga": (5, 18, ["rip_record_presses"]),
    "rip_record_polubotok": (5, 19, ["rip_record_ladoga"]),
    "rip_record_serfdom": (5, 20, ["rip_record_polubotok"]),
    "rip_record_presses_classic": (5, 8, ["rus_alaskan_colony"]),
    "rip_record_ladoga_classic": (5, 9, ["rip_record_presses_classic"]),
    "rip_record_polubotok_classic": (5, 10, ["rip_record_ladoga_classic"]),
    "rip_record_serfdom_classic": (5, 11, ["rip_record_polubotok_classic"]),
    "rip_record_presses_vanilla": (5, 7, ["subjugate_crimea"]),
    "rip_record_ladoga_vanilla": (5, 8, ["rip_record_presses_vanilla"]),
    "rip_record_polubotok_vanilla": (5, 9, ["rip_record_ladoga_vanilla"]),
    "rip_record_serfdom_vanilla": (5, 10, ["rip_record_polubotok_vanilla"]),
}

TWIN_SUFFIXES = ("_classic", "_vanilla")

event_blocks = dict((re.search(r"id = (rip_historical_record\.\d+)", block)[1], block)
                    for _, block in keyed_blocks(events, "country_event"))
calls = Counter()
seen = {tag: {} for tag in expected}
seen_twins = {tag: defaultdict(dict) for tag in expected}
placed_entries = {}
keys = set()
twin_bases = {}
twins_by_base = defaultdict(list)

for _, slot, potential, entries in parse_series_in_file(path):
    (tag,) = re.findall(r"\btag = (\w+)", potential)
    for name, row, parents in entries:
        trigger = named_block(named_block(missions, name), "trigger")
        if name == "rip_record_presses":
            assert not parents and "mission_completed = rus_the_courts_direction" in trigger, (name, parents)
        else:
            assert parents, f"{name} must have a parent in required_missions"
        placed_entries[name] = (slot, row, parents)
        if name in expected_ties:
            assert (slot, row, parents) == expected_ties[name], (name, (slot, row, parents))
        effect = named_block(named_block(missions, name), "effect")
        year = int(re.search(r"is_year = (\d+)", trigger)[1])
        event = re.search(r"id = (rip_historical_record\.\d+)", effect)[1]
        suffix = next((s for s in TWIN_SUFFIXES if name.endswith(s)), None)
        if suffix is not None:
            base_name = name.removesuffix(suffix)
            key = base_name.removeprefix("rip_record_")
            assert key not in seen_twins[tag][suffix], name
            seen_twins[tag][suffix][key] = (year, event)
            twin_bases[name] = base_name
            twins_by_base[base_name].append(name)
            assert f"mission_completed = {base_name}" in effect, name
            keys.update((name + "_title", name + "_desc"))
            continue
        key = name.removeprefix("rip_record_")
        assert key not in seen[tag], name
        seen[tag][key] = year
        calls[event] += 1
        body = event_blocks[event]
        assert "is_triggered_only = yes" in body
        redress, refusal = [opt for _, opt in keyed_blocks(body, "option")]
        currency, cost = re.search(r"add_(treasury|adm_power|dip_power|mil_power) = -(\d+)", redress).groups()
        assert f"{currency} = {cost}" in trigger and "trigger =" not in refusal
        for option in (redress, refusal):
            for province in re.findall(r"(?m)^\s*(\d+) = \{\s*$", option):
                assert f"limit = {{ {province} = {{ country_or_non_sovereign_subject_holds = ROOT }} }}" in option
        keys.update((name + "_title", name + "_desc", event + ".t", event + ".d", event + ".a", event + ".b"))

assert seen == expected and calls == Counter({key: 1 for key in event_blocks})
for tag, by_suffix in seen_twins.items():
    for suffix, twins in by_suffix.items():
        for key, (year, event) in twins.items():
            assert seen[tag][key] == year, (tag, suffix, key, year)
            base_name = f"rip_record_{key}"
            twin_name = f"{base_name}{suffix}"
            base_effect = named_block(named_block(missions, base_name), "effect")
            twin_effect = named_block(named_block(missions, twin_name), "effect")
            assert re.search(r"id = (rip_historical_record\.\d+)", base_effect)[1] == event, (tag, key, event)
            assert f"mission_completed = {twin_name}" in base_effect, (tag, twin_name)
            for sibling in twins_by_base[base_name]:
                if sibling != twin_name:
                    assert f"mission_completed = {sibling}" in twin_effect, (twin_name, sibling)

for lang in ("english", "french", "german", "spanish"):
    loc = read(f"localisation/RIP_shared_ruthenian_historical_record_l_{lang}.yml")
    entries_loc = re.findall(r'^ (\S+):0 "([^"\n]+)"$', loc, re.M)
    entry_map = dict(entries_loc)
    assert len(entries_loc) == len(entry_map)
    assert keys | {"rip_record_unredressed", "desc_rip_record_unredressed"} == set(entry_map)
    for cname, bname in twin_bases.items():
        assert entry_map[f"{cname}_title"] == f"${bname}_title$", (lang, cname)
        assert entry_map[f"{cname}_desc"] == f"${bname}_desc$", (lang, cname)

if vanilla_root() is not None:
    files = mg.load_files(False)
    all_dlc = set()
    for txt in files.values():
        all_dlc.update(re.findall(r'has_dlc = "([^"]+)"', txt))
    grid_cases = (
        ("CRI (Winds of Change)", "CRI", None, "rip_record_kyiv_captives", "rip_record_kyiv_captives_classic"),
        ("CRI (classic)", "CRI", "Winds of Change", "rip_record_kyiv_captives_classic", "rip_record_kyiv_captives"),
        ("LIT (Lions of the North)", "LIT", None, "rip_record_volhynian_expulsion", "rip_record_volhynian_expulsion_classic"),
        ("LIT (classic)", "LIT", "Lions of the North", "rip_record_volhynian_expulsion_classic", "rip_record_volhynian_expulsion"),
    )
    for label, tag, lacks, active_m, inactive_m in grid_cases:
        placed = mg.layout(files, mg.Context(tag, all_dlc - ({lacks} if lacks else set())))
        assert active_m in placed, f"{label}: {active_m} not placed"
        assert inactive_m not in placed, f"{label}: {inactive_m} should not share screen with {active_m}"
        want_slot, want_row, want_parents = expected_ties[active_m]
        slot, row, req, _, _ = placed[active_m]
        assert (slot, row, req) == (want_slot, want_row, want_parents), (label, active_m, (slot, row, req))
        parent = want_parents[0]
        assert parent in placed, f"{label}: missing parent {parent}"
        p_slot, p_row, *_ = placed[parent]
        assert p_slot == slot and p_row == row - 1, (label, parent, (p_slot, p_row), (slot, row))

    for label, ctx in (("PLC (all DLC)", mg.Context("PLC", all_dlc)), ("PLC (no DLC)", mg.Context("PLC", set()))):
        placed = mg.layout(files, ctx)
        for m in ("rip_record_solonytsia", "rip_record_kodnia"):
            assert m in placed, f"{label}: {m} not placed"
            want_slot, want_row, want_parents = expected_ties[m]
            slot, row, req, _, _ = placed[m]
            assert (slot, row, req) == (want_slot, want_row, want_parents), (label, m, (slot, row, req))
            parent = want_parents[0]
            assert parent in placed, f"{label}: missing parent {parent}"
            p_slot, p_row, *_ = placed[parent]
            assert p_slot == slot and p_row == row - 1, (label, parent, (p_slot, p_row), (slot, row))

    rus_dom_expected = {
        "rip_record_baturyn": (1, 20, ["rip_rus_ruthenian_press_rus"]),
        "rip_record_chortomlyk": (1, 21, ["rip_record_baturyn"]),
        "rip_record_new_sich": (1, 22, ["rip_record_chortomlyk"]),
        "rip_record_solovki": (1, 23, ["rip_record_new_sich"]),
        "rip_record_presses": (5, 17, []),
        "rip_record_ladoga": (5, 18, ["rip_record_presses"]),
        "rip_record_polubotok": (5, 19, ["rip_record_ladoga"]),
        "rip_record_serfdom": (5, 20, ["rip_record_polubotok"]),
    }
    rus_tr_expected = {
        "rip_record_baturyn_classic": (1, 9, ["rip_rus_ruthenian_press_alt"]),
        "rip_record_chortomlyk_classic": (1, 10, ["rip_record_baturyn_classic"]),
        "rip_record_new_sich_classic": (1, 11, ["rip_record_chortomlyk_classic"]),
        "rip_record_solovki_classic": (1, 12, ["rip_record_new_sich_classic"]),
        "rip_record_presses_classic": (5, 8, ["rus_alaskan_colony"]),
        "rip_record_ladoga_classic": (5, 9, ["rip_record_presses_classic"]),
        "rip_record_polubotok_classic": (5, 10, ["rip_record_ladoga_classic"]),
        "rip_record_serfdom_classic": (5, 11, ["rip_record_polubotok_classic"]),
    }
    rus_nodlc_expected = {
        "rip_record_baturyn_classic": (1, 10, ["rip_rus_ruthenian_press_alt"]),
        "rip_record_chortomlyk_classic": (1, 11, ["rip_record_baturyn_classic"]),
        "rip_record_new_sich_classic": (1, 12, ["rip_record_chortomlyk_classic"]),
        "rip_record_solovki_classic": (1, 13, ["rip_record_new_sich_classic"]),
        "rip_record_presses_vanilla": (5, 7, ["subjugate_crimea"]),
        "rip_record_ladoga_vanilla": (5, 8, ["rip_record_presses_vanilla"]),
        "rip_record_polubotok_vanilla": (5, 9, ["rip_record_ladoga_vanilla"]),
        "rip_record_serfdom_vanilla": (5, 10, ["rip_record_polubotok_vanilla"]),
    }
    all_rus_names = set(rus_dom_expected) | set(rus_tr_expected) | set(rus_nodlc_expected)
    for label, ctx, exp in (
        ("RUS (Domination)", mg.Context("RUS", all_dlc), rus_dom_expected),
        ("RUS (Domination, modernized + rev)", mg.Context("RUS", all_dlc, flags={"rus_modernized_russia", "rus_has_rev_missions"}), rus_dom_expected),
        ("RUS (Domination, from NOV, modernized)", mg.Context("RUS", all_dlc, flags={"rus_modernized_russia"}, was_tags={"NOV"}), rus_dom_expected),
        ("RUS (Third Rome only)", mg.Context("RUS", {"Third Rome"}), rus_tr_expected),
        ("RUS (no DLC)", mg.Context("RUS", set()), rus_nodlc_expected),
    ):
        placed = mg.layout(files, ctx)
        for m in all_rus_names - set(exp):
            assert m not in placed, f"{label}: inactive {m} should not share screen"
        for m, (want_slot, want_row, want_parents) in exp.items():
            assert m in placed, f"{label}: {m} not placed"
            slot, row, req, _, _ = placed[m]
            assert (slot, row, req) == (want_slot, want_row, want_parents), (label, m, (slot, row, req))
            if not want_parents:
                assert "rus_the_courts_direction" in placed, f"{label}: missing trigger prerequisite rus_the_courts_direction"
                p_slot, p_row, *_ = placed["rus_the_courts_direction"]
                assert p_slot == slot and p_row < row, (label, (p_slot, p_row), (slot, row))
                if "rus_modernized_russia" in ctx.flags:
                    assert placed["rus_peters_reforms"][0] == slot and placed["rus_peters_reforms"][1] < row
            else:
                parent = want_parents[0]
                assert parent in placed, f"{label}: missing parent {parent}"
                p_slot, p_row, *_ = placed[parent]
                assert p_slot == slot and p_row == row - 1, (label, parent, (p_slot, p_row), (slot, row))

print(
    f"PASS: 13 dated, tag-specific missions (+{len(twin_bases)} DLC twins), "
    "13 distinct events, 26 options, grid ties and four catalogues"
)
