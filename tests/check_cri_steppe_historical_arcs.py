"""Static regression checks for Crimean northern arcs, ZAZ survival/revival, and 1648 HET emergence."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from clausewitz_testlib import keyed_blocks, matching_brace, named_block, normalized, read


LANGUAGES = ("english", "french", "german", "spanish")


def event_block(text: str, event_id: str) -> str:
    m = re.search(rf"(?m)^country_event\s*=\s*\{{\s*id\s*=\s*{re.escape(event_id)}\b", text)
    assert m, f"missing country_event {event_id}"
    start = m.start()
    brace = text.find("{", start)
    return text[start : matching_brace(text, brace) + 1]


def check_frontier_restoration() -> None:
    text = read("events/RIP_shared_steppe_FrontierRestoration.txt")
    ev1 = event_block(text, "rip_frontier_restoration.1")
    ev2 = event_block(text, "rip_frontier_restoration.2")
    assert "NOT = { any_owned_province = { is_core = CRI NOT = { area = crimea_area } } }" not in ev1
    assert "NOT = { any_owned_province = { is_core = ZAZ NOT = { area = zaporizhia_area } } }" not in ev2
    assert "remove_core = CRI" in ev1 and "change_religion = sunni" in ev1
    assert "remove_core = ZAZ" in ev2
    for token in (
        "change_religion = orthodox",
        "change_government = republic",
        "add_government_reform = rip_cossacks_reform",
    ):
        assert token in ev2, f"rip_frontier_restoration.2 missing {token}"


def check_zaz_early_defence() -> None:
    text = read("common/triggered_modifiers/RIP_ZAZ_early_defence.txt")
    mod = named_block(text, "rip_zaz_early_defence")
    assert "tag = ZAZ" in mod and "NOT = { is_year = 1510 }" in mod and "283 = { owned_by = ROOT }" in mod
    for lang in LANGUAGES:
        loc = read(f"localisation/RIP_shared_steppe_restoration_l_{lang}.yml")
        for key in ("rip_zaz_early_defence:", "desc_rip_zaz_early_defence:"):
            assert key in loc, f"{lang} restoration loc missing {key}"


def check_khmelnytsky_emergence() -> None:
    disaster = named_block(read("common/disasters/shared_ruthenian_disasters.txt"), "khmelnytsky_uprising")
    potential = named_block(disaster, "potential")
    can_start = named_block(disaster, "can_start")
    assert "is_year = 1620" in potential and "NOT = { is_year = 1660 }" in potential
    for flag in ("union_of_brest_happened", "plc_hierarchy_proscribed", "jesuit_missions_ruthenia"):
        assert flag in can_start, f"khmelnytsky_uprising.can_start missing {flag}"

    text = read("events/RIP_shared_cossack_KhmelnytskyUprisings.txt")
    ev12 = event_block(text, "khmelnytsky_events.12")
    ev13 = event_block(text, "khmelnytsky_events.13")
    for token in ('name = "Bohdan"', 'dynasty = "Khmelnytsky"', "add_government_reform = rip_cossacks_reform", "vassalize = HET", "id = khmelnytsky_events.13"):
        assert token in ev12, f"khmelnytsky_events.12 missing {token}"
    eligible_provinces = re.findall(r"province_id\s*=\s*(\d+)", named_block(ev12, "trigger"))
    options = [normalized(option) for _, option in keyed_blocks(ev12, "option")]
    assert len(options) == 2 and eligible_provinces
    for option in options:
        for province in eligible_provinces:
            assert (f"limit = {{ owns = {province} {province} = {{ is_capital = no }} }} "
                    f"{province} = {{ add_core = HET cede_province = HET }}") in option, (
                        f"Eligible province {province} must be usable by both HET options"
                    )
    assert "tag = CRI" in ev13 and "exists = HET" in ev13 and "create_alliance = HET" in ev13
    for lang in LANGUAGES:
        loc = read(f"localisation/RIP_shared_cossack_hetmanate_emergence_l_{lang}.yml")
        for prefix in ("khmelnytsky_events.12", "khmelnytsky_events.13"):
            for suffix in ("t", "d", "a", "b"):
                key = f"{prefix}.{suffix}:"
                assert key in loc, f"{lang} hetmanate loc missing {key}"


def check_crimean_northern_arcs() -> None:
    prot = read("common/scripted_triggers/rip_crimean_protection_triggers.txt")
    assert "is_year = 1475" in prot and "NOT = { is_year = 1545 }" in prot

    mods = read("common/event_modifiers/RIP_CRI_northern_campaigns_modifiers.txt")
    for mod in ("rip_cri_1521_oka_campaign", "rip_cri_1571_moscow_campaign", "rip_cri_wild_fields_pressure"):
        assert re.search(rf"(?m)^{mod}\s*=\s*\{{", mods), f"missing modifier {mod}"

    ev_text = read("events/RIP_CRI_NorthernCampaigns.txt")
    for i in range(1, 7):
        blk = event_block(ev_text, f"rip_cri_north.{i}")
        assert blk, f"missing rip_cri_north.{i}"
        # Every war declaration must be guarded against subject/active war/truce
        if "declare_war_with_cb" in blk:
            assert "is_subject = no" in blk and "is_at_war = no" in blk and "truce_with" in blk, (
                f"rip_cri_north.{i}: unguarded declare_war_with_cb"
            )

    for lang in LANGUAGES:
        loc = read(f"localisation/RIP_CRI_northern_campaigns_l_{lang}.yml")
        for mod in ("rip_cri_1521_oka_campaign", "rip_cri_1571_moscow_campaign", "rip_cri_wild_fields_pressure"):
            assert f"{mod}:" in loc and f"desc_{mod}:" in loc, f"{lang} missing {mod} loc"
        for i in range(1, 7):
            for suffix in ("t", "d", "a", "b"):
                key = f"rip_cri_north.{i}.{suffix}:"
                assert key in loc, f"{lang} missing {key}"


def check_ottoman_imperial_arcs() -> None:
    stab = read("common/triggered_modifiers/RIP_TUR_ai_stability.txt")
    mit = named_block(stab, "rip_tur_ai_disaster_mitigation")
    cap = named_block(stab, "rip_tur_ai_constantinople_defence")
    assert "tag = TUR" in mit and "ai = yes" in mit and "is_year = 1600" in mit
    for dis in ("tur_disaster_ottoman_power_struggle", "tur_disaster_pasha_decadence", "rip_tur_ruina_scorched_earth", "rip_tur_captive_galley_revolt"):
        assert dis in mit, f"rip_tur_ai_disaster_mitigation missing {dis}"
    assert "tag = TUR" in cap and "ai = yes" in cap and "151 = {" in cap and "is_capital = yes" in cap

    oa = read("common/on_actions/RIP_TUR_ai_stability_on_actions.txt")
    assert "has_government_mechanic = ottoman_decadence_mechanic" in oa and "ai = yes" in oa and "value = -2" in oa

    prot = read("common/scripted_triggers/rip_crimean_protection_triggers.txt")
    assert "owned_by = GEN" in prot and "is_year = 1480" in prot
    prot_ev = read("events/RIP_CRI_OttomanProtection.txt")
    resp = event_block(prot_ev, "rip_cri_protection.2")
    assert "cb_vassalize_mission" in resp and "cede_province" not in resp

    mods = read("common/event_modifiers/RIP_TUR_imperial_campaigns_modifiers.txt")
    for mod in ("rip_tur_selim_egypt_campaign", "rip_tur_bosphorus_garrison"):
        assert re.search(rf"(?m)^{mod}\s*=\s*\{{", mods), f"missing {mod}"

    tur_ev = read("events/RIP_TUR_ImperialCampaigns.txt")
    c1 = event_block(tur_ev, "rip_tur_camp.1")
    c2 = event_block(tur_ev, "rip_tur_camp.2")
    c3 = event_block(tur_ev, "rip_tur_camp.3")
    assert "is_year = 1512" in c1 and "truce_with = MAM" in c1 and "cb_ottoman_invasion" in c1
    assert "361 = {" in c2 and "ai = yes" in c2 and "subject_type = eyalet" in c2 and "vassalize = MAM" in c2
    assert "151 = {" in c3 and "rip_tur_bosphorus_garrison" in c3

    for lang in LANGUAGES:
        loc = read(f"localisation/RIP_TUR_imperial_campaigns_l_{lang}.yml")
        for mod in ("rip_tur_ai_disaster_mitigation", "rip_tur_ai_constantinople_defence", "rip_tur_selim_egypt_campaign", "rip_tur_bosphorus_garrison"):
            assert f"{mod}:" in loc and f"desc_{mod}:" in loc, f"{lang} missing {mod} loc"
        for eid, suffixes in (("1", "tdab"), ("2", "tdab"), ("3", "tda")):
            for sfx in suffixes:
                assert f"rip_tur_camp.{eid}.{sfx}:" in loc, f"{lang} missing rip_tur_camp.{eid}.{sfx}"


def main() -> int:
    check_frontier_restoration()
    check_zaz_early_defence()
    check_khmelnytsky_emergence()
    check_crimean_northern_arcs()
    check_ottoman_imperial_arcs()
    print("PASS: Crimean northern arcs, ZAZ restoration/early defence, 1648 HET emergence, and Ottoman imperial stability/Egypt arcs verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
