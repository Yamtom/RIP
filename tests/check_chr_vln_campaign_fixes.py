"""Static regression checks for 2026-12-13 CHR & VLN campaign fixes."""

from __future__ import annotations

import re

from clausewitz_testlib import keyed_blocks, named_block, normalized, read


def check_vln_defend_lutsk_mission() -> None:
    legacy = read("missions/zzz_VOL_VLN_Legacy_Transition.txt")
    arch = named_block(legacy, "VLN_alt_history_independence_arch")
    assert "slot = 4" in arch

    decl = named_block(arch, "VLN_declare_independence")
    defend = named_block(arch, "VLN_defend_lutsk_crossings")
    unite = named_block(arch, "VLN_unite_galicia")
    north = named_block(arch, "VLN_integrate_north")
    restore = named_block(arch, "VLN_restore_ruthenia")

    assert "position = 1" in decl
    assert "position = 2" in defend and "required_missions = { VLN_declare_independence }" in normalized(defend)
    assert "position = 3" in unite and "required_missions = { VLN_defend_lutsk_crossings }" in normalized(unite)
    assert "position = 4" in north and "position = 5" in restore

    defend_trig = normalized(named_block(defend, "trigger"))
    assert "vln_defend_lutsk_primary_tt" in defend_trig
    assert "vln_defend_lutsk_fallback_tt" in defend_trig
    assert "279 = {" in defend_trig
    assert "NOT = { owns_core_province = 279 }" in defend_trig

    defend_eff = normalized(named_block(defend, "effect"))
    assert "vln_lutsk_crossings_defense" in defend_eff
    assert "vln_lutsk_crossings_aid" in defend_eff
    assert "vln_lutsk_garrison_works" in defend_eff
    assert "vln_rallied_seat_defense" in defend_eff


def check_chr_1508_recovery_path() -> None:
    chr_missions = read("missions/Chernihiv_Missions.txt")
    expand = named_block(chr_missions, "chr_expand_country_mission")
    manpower = named_block(chr_missions, "chr_Manpower")

    expand_trig = normalized(named_block(expand, "trigger"))
    assert "grown_by_development = 50" in expand_trig
    for tt in (
        "chr_1508_defend_crossings_tt",
        "chr_1508_pereiaslav_admin_tt",
        "chr_1508_frontier_compact_tt",
    ):
        assert tt in expand_trig, tt
    assert "2407 = {" in expand_trig
    assert "NOT = { owns_core_province = 289 }" in expand_trig

    expand_eff = normalized(named_block(expand, "effect"))
    assert "chr_pereiaslav_recovery" in expand_eff
    assert "add_permanent_claim = ROOT" in expand_eff

    manpower_trig = normalized(named_block(manpower, "trigger"))
    assert "manpower_percentage = 1" in manpower_trig
    assert "chr_manpower_exile_tt" in manpower_trig
    assert "manpower_percentage = 0.65" in manpower_trig


def check_regional_institutions_and_shared_flags() -> None:
    for prov_path in (
        "history/provinces/279 - Volhynia.txt",
        "history/provinces/2962 - Rowne.txt",
        "history/provinces/4539 - Kremenets.txt",
    ):
        prov_text = normalized(read(prov_path))
        assert "religion = orthodox" in prov_text, prov_path
        assert "religion = catholic" not in prov_text, prov_path

    # Volhynia regional continuity (courts, church brotherhoods, Ostroh Academy)
    vln_reg = read("events/RIP_VLN_RegionalInstitutions.txt")
    vln_event_blocks = {
        match.group(1): b
        for _, b in keyed_blocks(vln_reg, "country_event")
        if (match := re.search(r"\bid\s*=\s*(rip_vln_regional\.\d+)", b))
    }
    vln_events = {eid: normalized(b) for eid, b in vln_event_blocks.items()}
    assert set(vln_events) == {
        "rip_vln_regional.1",
        "rip_vln_regional.2",
        "rip_vln_regional.3",
        "rip_vln_regional.4",
        "rip_vln_regional.5",
        "rip_vln_regional.6",
    }
    for prov_path in (
        "history/provinces/279 - Volhynia.txt",
        "history/provinces/2962 - Rowne.txt",
        "history/provinces/4539 - Kremenets.txt",
    ):
        history = normalized(read(prov_path))
        assert "1452.2.10 = { owner = LIT controller = LIT add_core = LIT }" in history
        assert "1569.3.26 = { owner = POL controller = POL add_core = POL }" in history
    crown = vln_events["rip_vln_regional.6"]
    assert "is_year = 1569" in crown and "OR = { tag = POL tag = PLC }" in crown
    assert "set_province_flag = rip_vln_crown_offices_settled" in crown
    assert "change_religion" not in crown
    assert "NOT = { tag = VLN }" in vln_events["rip_vln_regional.1"]
    assert "NOT = { tag = VOL }" in vln_events["rip_vln_regional.1"]
    assert "owns_core_province = 279" in vln_events["rip_vln_regional.1"]
    assert "controls = 279" in vln_events["rip_vln_regional.1"]
    assert "rip_vln_courts_settled" in vln_events["rip_vln_regional.1"]
    assert "rip_vln_local_courts" in vln_events["rip_vln_regional.1"]
    assert "owns_core_province = 279" in vln_events["rip_vln_regional.2"]
    assert "controls = 279" in vln_events["rip_vln_regional.2"]
    assert "rip_vln_church_communities_settled" in vln_events["rip_vln_regional.2"]
    assert "rip_vln_church_brotherhoods" in vln_events["rip_vln_regional.2"]
    assert "rip_ostroh_academy_established" in vln_events["rip_vln_regional.3"]
    assert "rip_ostroh_academy_seat" in vln_events["rip_vln_regional.3"]
    academy_opts = {
        re.search(r"\bname\s*=\s*(rip_vln_regional\.3\.[ab])", opt).group(1): normalized(opt)
        for _, opt in keyed_blocks(vln_event_blocks["rip_vln_regional.3"], "option")
    }
    assert set(academy_opts) == {"rip_vln_regional.3.a", "rip_vln_regional.3.b"}
    for opt_name, opt_body in academy_opts.items():
        assert "set_province_flag = rip_ostroh_academy_established" in opt_body, opt_name
        assert "add_building = university" in opt_body, opt_name

    lutsk_succ = vln_events["rip_vln_regional.4"]
    assert "is_year = 1452" in lutsk_succ and "NOT = { is_year = 1465 }" in lutsk_succ
    assert "is_at_war = no" in lutsk_succ and "is_subject = no" in lutsk_succ
    assert "owns_core_province = 279" in lutsk_succ and "alliance_with = LIT" in lutsk_succ
    assert "has_opinion = { who = ROOT value = 75 }" in lutsk_succ
    assert "LIT = { vassalize = ROOT }" in lutsk_succ
    assert "name = rip_vln_local_courts duration = 9125" in lutsk_succ
    assert "rip_vln_regional.4.b" in lutsk_succ

    press_event = vln_events["rip_vln_regional.5"]
    assert "is_year = 1581" in press_event and "controls = 2962" in press_event
    assert "has_institution = printing_press" in press_event and "treasury = 50" in press_event
    assert "has_province_flag = rip_ostroh_academy_established" in press_event
    assert "NOT = { has_province_modifier = vol_ostroh_printing_house }" in press_event
    assert "name = vol_ostroh_printing_house duration = -1" in press_event
    assert "country_event = { id = vol_path_events.9 }" in press_event
    press_opts = {
        re.search(r"\bname\s*=\s*(rip_vln_regional\.5\.[ab])", opt).group(1): normalized(opt)
        for _, opt in keyed_blocks(vln_event_blocks["rip_vln_regional.5"], "option")
    }
    assert set(press_opts) == {"rip_vln_regional.5.a", "rip_vln_regional.5.b"}
    assert "treasury = 50" in press_opts["rip_vln_regional.5.a"]
    assert "set_country_flag = rip_ostroh_bible_declined" in press_opts["rip_vln_regional.5.b"]

    legacy = read("missions/zzz_VOL_VLN_Legacy_Transition.txt")
    vol_m = read("missions/Volhynia_Missions.txt")
    vol_uni = named_block(vol_m, "VOL_university_expansion")
    vol_court = named_block(vol_m, "VOL_renaissance_court")
    assert "set_province_flag = rip_ostroh_academy_established" in normalized(named_block(legacy, "VLN_ostrozkyi_patrons"))
    assert "set_province_flag = rip_ostroh_academy_established" in normalized(vol_uni)
    assert "has_province_flag = rip_ostroh_academy_established" in normalized(named_block(vol_uni, "trigger"))
    assert "NOT = { has_province_modifier = vol_ostroh_printing_house }" in normalized(named_block(vol_court, "effect"))
    for source, mission in ((legacy, "VLN_ostrozkyi_patrons"), (vol_m, "VOL_university_expansion")):
        effect = named_block(named_block(source, mission), "effect")
        assert "NOT = { has_province_flag = rip_ostroh_academy_established }" in normalized(effect)

    # Chernihiv-Sivershchyna regional processes + sync with chr_history.4..6
    chr_hist = read("events/RIP_CHR_ChernihivHistorical.txt")
    chr_hist_events = {
        re.search(r"\bid\s*=\s*(chr_history\.\d+)", b).group(1): normalized(b)
        for _, b in keyed_blocks(chr_hist, "country_event")
    }
    for eid, flag in (
        ("chr_history.4", "rip_chr_magdeburg_charter_settled"),
        ("chr_history.5", "rip_chr_voivodeship_settled"),
        ("chr_history.6", "rip_chr_regimental_order_settled"),
    ):
        assert f"NOT = {{ has_province_flag = {flag} }}" in chr_hist_events[eid]
        assert f"set_province_flag = {flag}" in chr_hist_events[eid]

    chr_reg = read("events/RIP_CHR_RegionalInstitutions.txt")
    chr_events = {
        re.search(r"\bid\s*=\s*(rip_chr_regional\.\d+)", b).group(1): normalized(b)
        for _, b in keyed_blocks(chr_reg, "country_event")
    }
    assert set(chr_events) == {
        "rip_chr_regional.1",
        "rip_chr_regional.2",
        "rip_chr_regional.3",
    }
    assert "rip_chr_magdeburg_charter_settled" in chr_events["rip_chr_regional.1"]
    assert "rip_chr_magdeburg_towns" in chr_events["rip_chr_regional.1"]
    assert "is_year = 1623" in chr_events["rip_chr_regional.1"]
    assert "has_estate = estate_burghers" in chr_events["rip_chr_regional.1"]
    assert "rip_chr_voivodeship_settled" in chr_events["rip_chr_regional.2"]
    assert "rip_chr_voivodeship_seat" in chr_events["rip_chr_regional.2"]
    assert "is_year = 1635" in chr_events["rip_chr_regional.2"]
    assert "has_province_modifier = rip_chr_magdeburg_towns" in chr_events["rip_chr_regional.2"]
    assert "rip_chr_regimental_order_settled" in chr_events["rip_chr_regional.3"]
    assert "rip_chr_cossack_regiments" in chr_events["rip_chr_regional.3"]
    assert "is_year = 1648" in chr_events["rip_chr_regional.3"]
    assert "has_estate = estate_cossacks" in chr_events["rip_chr_regional.3"]
    seat = normalized(named_block(read("common/scripted_triggers/chr_path_state_triggers.txt"),
                                 "chr_controlled_institution_seat"))
    assert seat == ("chr_controlled_institution_seat = { OR = { area = chernigov_area "
                    "province_id = 4244 } controlled_by = ROOT is_core = ROOT }")
    for regional in chr_events.values():
        assert "owns_core_province = 289" in regional and "controls = 289" in regional
        assert regional.count("every_owned_province = { limit = { chr_controlled_institution_seat = yes }") == 2
    assert "num_of_owned_provinces_with = { value = 2 chr_controlled_institution_seat = yes }" in chr_events["rip_chr_regional.2"]
    deulino = read("events/RIP_MOS_RUS_TimeOfTroubles.txt")
    signatory = "rip_chr_deulino_signatory"
    assert f"set_country_flag = {signatory}" in deulino
    assert f"has_country_flag = {signatory}" in chr_events["rip_chr_regional.2"]


def check_modifiers_and_efigs() -> None:
    vln_mods = read("common/event_modifiers/VLN_government_modifiers.txt")
    for mod in (
        "vln_lutsk_crossings_defense",
        "vln_lutsk_crossings_aid",
        "vln_lutsk_garrison_works",
        "vln_rallied_seat_defense",
        "rip_vln_local_courts",
        "rip_vln_crown_courts_tension",
        "rip_vln_church_brotherhoods",
        "rip_vln_confessional_pressure",
        "rip_ostroh_academy_seat",
        "rip_ostroh_magnate_patronage",
    ):
        assert re.search(rf"(?m)^{re.escape(mod)}\s*=\s*\{{", vln_mods), mod

    chr_mods = read("common/event_modifiers/RIP_CHR_modifiers.txt")
    for mod in (
        "chr_pereiaslav_recovery",
        "rip_chr_magdeburg_towns",
        "rip_chr_starosta_dues",
        "rip_chr_voivodeship_seat",
        "rip_chr_voivodeship_burghers",
        "rip_chr_cossack_regiments",
        "rip_chr_regimental_magistrats",
    ):
        assert re.search(rf"(?m)^{re.escape(mod)}\s*=\s*\{{", chr_mods), mod

    vln_keys = (
        "VLN_defend_lutsk_crossings_title",
        "VLN_defend_lutsk_crossings_desc",
        "vln_defend_lutsk_primary_tt",
        "vln_defend_lutsk_fallback_tt",
        "rip_vln_regional.1.t",
        "rip_vln_regional.2.t",
        "rip_vln_regional.3.t",
        "rip_vln_regional.4.t",
        "rip_vln_regional.4.d",
        "rip_vln_regional.4.a",
        "rip_vln_regional.4.b",
        "rip_vln_regional.5.t",
        "rip_vln_regional.5.d",
        "rip_vln_regional.5.a",
        "rip_vln_regional.5.b",
        "rip_vln_local_courts",
        "rip_vln_church_brotherhoods",
        "rip_ostroh_academy_seat",
    )
    for lang, path in (
        ("english", "localisation/RIP_VLN_realm_l_english.yml"),
        ("french", "localisation/replace/RIP_VLN_content_l_french.yml"),
        ("german", "localisation/replace/RIP_VLN_content_l_german.yml"),
        ("spanish", "localisation/replace/RIP_VLN_content_l_spanish.yml"),
    ):
        text = read(path)
        for key in vln_keys:
            assert f" {key}:0 " in text, (lang, key)

    chr_keys = (
        "chr_1508_defend_crossings_tt",
        "chr_1508_pereiaslav_admin_tt",
        "chr_1508_frontier_compact_tt",
        "chr_manpower_exile_tt",
        "chr_pereiaslav_recovery",
        "rip_chr_regional.1.t",
        "rip_chr_regional.2.t",
        "rip_chr_regional.3.t",
        "rip_chr_magdeburg_towns",
        "rip_chr_voivodeship_seat",
        "rip_chr_cossack_regiments",
    )
    for lang, path in (
        ("english", "localisation/RIP_CHR_realm_l_english.yml"),
        ("french", "localisation/replace/RIP_CHR_content_l_french.yml"),
        ("german", "localisation/replace/RIP_CHR_content_l_german.yml"),
        ("spanish", "localisation/replace/RIP_CHR_content_l_spanish.yml"),
    ):
        text = read(path)
        for key in chr_keys:
            assert f" {key}:0 " in text, (lang, key)


def main() -> None:
    check_vln_defend_lutsk_mission()
    check_chr_1508_recovery_path()
    check_regional_institutions_and_shared_flags()
    check_modifiers_and_efigs()
    print("CHR/VLN CAMPAIGN FIXES PASS: Lutsk crossings mission, 1508 CHR path, shared regional institution events & EFIGS")


if __name__ == "__main__":
    main()
