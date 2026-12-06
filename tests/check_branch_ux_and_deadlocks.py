"""Regression contracts for diplomatic deadlock fixes, promise-to-state alignment, and branching UX clarity."""
from __future__ import annotations

import re

from clausewitz_testlib import keyed_blocks, named_block, normalized, read


def english_loc() -> dict[str, str]:
    out: dict[str, str] = {}
    for rel in (
        "localisation/RIP_shared_ruthenian_accords_l_english.yml",
        "localisation/RIP_KIE_realm_l_english.yml",
        "localisation/RIP_PDL_realm_l_english.yml",
        "localisation/RIP_CHR_realm_l_english.yml",
        "localisation/RIP_shared_commonwealth_affairs_l_english.yml",
        "localisation/RIP_ZAZ_HET_missions_l_english.yml",
        "localisation/RIP_HET_realm_l_english.yml",
        "localisation/RIP_VOL_realm_l_english.yml",
        "localisation/RIP_UZH_realm_l_english.yml",
        "localisation/RIP_shared_ruthenian_expeditions_l_english.yml",
        "localisation/RIP_shared_ruthenian_intro_l_english.yml",
    ):
        for key, val in re.findall(r'^ ([A-Za-z0-9_.\-]+):\d+\s+"(.*)"\s*$', read(rel), re.M):
            out[key] = val
    return out


def check_diplomatic_deadlocks() -> None:
    accords_eff = read("common/scripted_effects/rip_sovereign_accord_effects.txt")
    update_accord = normalized(named_block(accords_eff, "rip_update_sovereign_accord"))
    assert "clr_country_flag = $signed$" in update_accord
    assert "set_country_flag = $refused$" in update_accord
    update_all = normalized(named_block(accords_eff, "rip_update_sovereign_accords"))
    assert "owns_or_non_sovereign_subject_of = 1756" in update_all
    for refused in ("rip_hadiach_accord_refused", "rip_kyiv_accord_refused", "rip_dniester_accord_refused"):
        assert f"refused = {refused}" in update_all, refused

    kyiv_succ = read("missions/Kyiv_Successors_Missions.txt")
    league = named_block(kyiv_succ, "UKR_defensive_league")
    league_trig = normalized(named_block(league, "trigger"))
    assert "rip_kyiv_league_consolidated_tt" in league_trig
    for pid in ("279", "289", "2961"):
        assert f"{pid} = {{ country_or_non_sovereign_subject_holds = ROOT has_fort_building_trigger = yes }}" in league_trig
    assert "rip_kyiv_consolidated_watch" in normalized(named_block(league, "effect"))

    pdl = read("missions/Podillia_Missions.txt")
    pdl_series = named_block(pdl, "PDL_missions_galician_synergy")
    assert "exists = HLC" not in named_block(pdl_series, "potential")
    compact = named_block(pdl_series, "PDL_galician_compact")
    compact_trig = normalized(named_block(compact, "trigger"))
    assert "alliance_with = HLC" in compact_trig and "alliance_with = VOL" in compact_trig
    assert "2961 = { country_or_non_sovereign_subject_holds = ROOT }" in compact_trig
    compact_eff = normalized(named_block(compact, "effect"))
    assert "pdl_galician_compact_mod" in compact_eff and "add_trust" in compact_eff
    corridor = named_block(pdl_series, "PDL_trade_corridor")
    assert "alliance_with = ROOT" in normalized(named_block(corridor, "trigger"))
    assert "pdl_kamianets_lviv_corridor" in normalized(named_block(corridor, "effect"))

    chr_missions = read("missions/Chernihiv_Missions.txt")
    assert "chr_border_compacts_self_reliant_tt" in named_block(chr_missions, "chr_border_compacts")
    assert "chr_commonwealth_protectorate_fallback_tt" in named_block(chr_missions, "chr_commonwealth_protectorate_mission")
    assert "chr_muscovy_alliance_fallback_tt" in named_block(chr_missions, "chr_muscovy_auxiliaries_mission")

    zaz_trig = read("common/scripted_triggers/zaz_het_triggers.txt")
    for helper in (
        "zaz_cri_pact_or_control",
        "zaz_pol_pact_or_hegemony",
        "zaz_gol_pact_or_hegemony",
        "zaz_tur_pact_or_hegemony",
    ):
        assert named_block(zaz_trig, helper), helper

    zaz = read("missions/Zaporozhie_Missions.txt")
    for mission_name in (
        "ZAZ_CRI_tugay_bey_pact",
        "ZAZ_CRI_pontic_staple",
        "ZAZ_CRI_konotop_league",
        "ZAZ_CRI_black_sea_convoys",
        "ZAZ_CRI_doroshenko_accord",
    ):
        assert "zaz_cri_pact_or_control = yes" in normalized(named_block(zaz, mission_name)), mission_name
    for mission_name in ("ZAZ_TUR_brake_rus", "ZAZ_RUS_brack_tur"):
        trig = normalized(named_block(named_block(zaz, mission_name), "trigger"))
        assert "value = -190" not in trig, mission_name
        assert "value = -50" in trig and "is_rival" in trig, mission_name

    zaz_ev = read("events/RIP_ZAZ_ZAZmission.txt")
    ev6 = next(b for _, b in keyed_blocks(zaz_ev, "country_event") if "id = zaz_flavor_m_6.1" in b)
    ev7 = next(b for _, b in keyed_blocks(zaz_ev, "country_event") if "id = zaz_flavor_m_7.1" in b)
    assert "exists = TUR" in ev6 and "exists = RUM" in ev6
    assert "exists = TUR" in ev7 and "exists = RUM" in ev7


def check_promise_to_state_alignment() -> None:
    kie_shared = read("missions/Kyiv_Shared_Missions.txt")
    pat_eff = normalized(named_block(named_block(kie_shared, "KIE_patriarchy"), "effect"))
    assert "set_country_flag = rip_kyiv_see_elevated" in pat_eff
    assert "rip_kyiv_see_patronage" in pat_eff
    kie_mods = read("common/event_modifiers/RIP_KIE_modifiers.txt")
    assert named_block(kie_mods, "rip_kyiv_see_patronage")

    loc = english_loc()
    assert "Third Rome" not in loc["KIE_patriarchy_desc"]
    assert "permanent" not in loc["chr_dniepr_grain_exchange_desc"].lower()
    assert "permanent" not in loc["pol_professionalize_army_desc"].lower()
    assert "ą" not in loc["uzh_beskid_vistula_passes_desc"]
    assert "ą" not in loc["VOL_vistula_marches_desc"]


def check_branching_ux_clarity() -> None:
    loc = english_loc()
    tiers = ("Historical course", "Plausible departure", "Speculative venture")
    # Every major hub must carry tier framing and exclusivity/binding cues.
    expected = {
        "zaz_historically_accurate": ("Historical course", "Mutually exclusive"),
        "zaz_alternate_history": ("Plausible departure", "Mutually exclusive"),
        "rip_zaz_speculative_course_tt": ("Speculative venture",),
        "rip_zaz_only_zaz_irreversible_tt": ("Irreversible",),
        "chr_border_compacts_doctrine_preview_tt": ("Plausible departure", "Mutually exclusive", "irreversible"),
        "vol_austrian_path_tooltip": ("Plausible departure", "Mutually exclusive", "irreversible"),
        "vol_constitutional_path_tooltip": ("Plausible departure", "Mutually exclusive", "irreversible"),
        "uzh_identity_choice_preview_tt": ("Binding choice", "Mutually exclusive", "Irreversible"),
        "rip_uzh_identity_1a_tt": ("Plausible departure", "Mutually exclusive", "irreversible"),
        "rip_uzh_identity_1b_tt": ("Plausible departure", "Mutually exclusive", "irreversible"),
        "rip_uzh_identity_1c_tt": ("Historical course", "Mutually exclusive", "irreversible"),
        "pol_crown_integration_choice_tt": ("Historical course", "Mutually exclusive", "irreversible"),
        "pol_triatomic_union_choice_tt": ("Plausible departure", "Mutually exclusive", "irreversible"),
        "het_mazepa_swedish_course_tt": ("Historical course",),
        "het_mazepa_loyal_course_tt": ("Plausible departure",),
        "het_mazepa_neutral_course_tt": ("Plausible departure",),
        "rip_diaspora_counterfactual_epilogue_tt": ("Speculative venture",),
        "rip_intro.1.d": ("Historical", "Plausible", "Speculative", "Mutually exclusive"),
    }
    for key, markers in expected.items():
        val = loc[key]
        if key != "rip_zaz_only_zaz_irreversible_tt":
            assert any(t.lower() in val.lower() for t in ("Historical", "Plausible", "Speculative")), key
        for m in markers:
            assert m.lower() in val.lower(), (key, m, val)


def main() -> int:
    check_diplomatic_deadlocks()
    check_promise_to_state_alignment()
    check_branching_ux_clarity()
    print(
        "BRANCH UX & DEADLOCKS PASS: sovereign accord replacement & Kyiv fallback, "
        "Podillia/Chernihiv/Zaporizhia diplomatic fallbacks, KIE/PDL/CHR/POL state promises, "
        "and 7-hub path-tier + exclusivity framing verified (static only)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
