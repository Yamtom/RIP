"""Static regression contract for the Steppe raiding expansion package.

The checks are intentionally narrow: they validate reachability, target scope,
bounded cooldown/CB behavior, Kaffa policy wiring, and the documented province
IDs without trying to emulate the EU4 engine.
"""

from __future__ import annotations

import re
import sys

from clausewitz_testlib import ROOT, keyed_blocks, named_block, normalized, read

sys.path.insert(0, str(ROOT / "tools"))
from event_layout import statements


def require(failures: list[str], condition: bool, message: str) -> None:
    if not condition:
        failures.append(message)


def scalar(block: str, key: str) -> str | None:
    match = re.search(rf"\b{re.escape(key)}\s*=\s*([A-Za-z0-9_.-]+)", block)
    return match.group(1) if match else None


def event_block(text: str, event_id: str, kind: str = "country_event") -> str:
    candidates = [
        block for _, block in keyed_blocks(text, kind)
        if scalar(block, "id") == event_id and re.search(r"(?m)^\s*title\s*=", block)
    ]
    if candidates:
        return max(candidates, key=len)
    raise KeyError(f"{kind} id {event_id!r} not found")


def event_fields(event: str):
    return statements(event.split("{", 1)[1].rsplit("}", 1)[0])


def check_core_cycle(failures: list[str]) -> None:
    text = read("events/RIP_shared_steppe_SteppeRaiding.txt")
    organize = event_block(text, "steppe_raid.1")
    trigger = next(block for field, block in event_fields(organize) if field == "trigger")
    for eligibility in (
        "tag = CRI", "tag = NOG", "tag = KAZ", "tag = AST", "tag = GOL",
        "has_reform = steppe_horde", "has_reform = great_mongol_state_reform",
    ):
        require(failures, eligibility in trigger,
                f"steppe_raid.1: missing explicit raider eligibility {eligibility}")
    require(failures, "government_rank" not in trigger,
            "steppe_raid.1: government rank must not make every OPM a horde raider")

    descriptions = [block for field, block in event_fields(organize) if field == "desc"]
    require(failures, len(descriptions) == 2, "steppe_raid.1: missing historical or general description")
    if len(descriptions) == 2:
        historical, general = descriptions
        for marker in ('tag = CRI', 'has_ruler = "Haji I"', 'dynasty = "Giray"', 'has_regency = no',
                       'owns = 284', 'NOT = { is_year = 1467 }', 'desc = steppe_raid.1.d_haji'):
            require(failures, marker in historical, f"steppe_raid.1: missing Giray description guard {marker}")
        require(failures, 'trigger = { always = yes }' in general and 'desc = steppe_raid.1.d' in general,
                "steppe_raid.1: the last description must be the general fallback")

    target = event_block(text, "steppe_raid.2")
    for protection in (
        "glinski_tatar_settlement", "jagoldai_horde_settlement",
        "lipka_tatar_settlement", "zasechnaya_cherta_province",
    ):
        require(failures, protection in target,
                f"steppe_raid.2: {protection} is not integrated into raid protection")

    sale = raid_option(text, "steppe_raid.4", "steppe_raid.4.a")
    offer = raid_option(text, "steppe_raid.4", "steppe_raid.4.b")
    require(failures, "rip_feed_kaffa_market_effect = yes" in sale and "id = steppe_raid.5" not in sale,
            "steppe_raid.4.a: market sale must feed Kaffa without a ransom offer")
    require(failures, any("id = steppe_raid.5" in scope for _, scope in keyed_blocks(offer, "FROM")),
            "steppe_raid.4.b: ransom offer must go to the raided country")
    require(failures, "add_years_of_income" not in offer and "add_opinion" not in offer,
            "steppe_raid.4.b: the offer must wait for acceptance before paying or improving relations")
    require(failures, "custom_tooltip = steppe_raid.4.b.tt" in offer,
            "steppe_raid.4.b: the response-dependent ransom needs its option tooltip")
    response = event_block(text, "steppe_raid.5")
    peace = "NOT = { war_with = FROM }"
    require(failures, all(peace in normalized(named_block(branch, "trigger")) for branch in (offer, response)),
            "steppe_raid.5: the offer and response must both require peace between the courts")
    pay = raid_option(text, "steppe_raid.5", "steppe_raid.5.a")
    refuse = raid_option(text, "steppe_raid.5", "steppe_raid.5.b")
    require(failures, "add_years_of_income = -0.5" in pay and
            "add_years_of_income = 0.3" in named_block(pay, "FROM"),
            "steppe_raid.5.a: acceptance must charge the raided court and pay the raider")
    require(failures, "add_years_of_income" not in refuse and "modifier = steppe_raid_tribute" not in refuse,
            "steppe_raid.5.b: refusal must not pay the raider or grant the acceptance opinion")

    revenge = event_block(text, "steppe_raid.6")
    require(failures, "reverse_has_opinion_modifier" in revenge,
            "steppe_raid.6: retaliation checks the yasyr opinion in the wrong direction")
    require(failures, revenge.count("reverse_has_opinion_modifier") >= 2,
            "steppe_raid.6: trigger and target filter must use the same opinion direction")

    nogai = event_block(text, "steppe_raid.8")
    for province in ("owns = 282", "owns = 1756", "owns = 287"):
        require(failures, province in nogai,
                f"steppe_raid.8: correct migration target {province} is missing")
    for wrong in ("2410", "2447", "2416"):
        require(failures, wrong not in nogai,
                f"steppe_raid.8: stale wrong province id {wrong} remains")

    kalmyk = event_block(text, "steppe_raid.9")
    require(failures, "owns = 464" in kalmyk and "owns = 474" in kalmyk,
            "steppe_raid.9: Astrakhan/Yaik ownership contract is incomplete")
    require(failures, "1082" not in kalmyk,
            "steppe_raid.9: Kazan is still misidentified as Lower Yayik")


def check_new_chains(failures: list[str]) -> None:
    text = read("events/RIP_shared_steppe_SteppeRaiding.txt")

    don = event_block(text, "steppe_raid.11")
    for marker in (
        "lower_don_area", "azov_area", "cossacks_reform",
        "cossack_raid_cooldown", "id = steppe_raid.12",
        "rip_request_ottoman_crimean_reaction_effect = yes",
    ):
        require(failures, marker in don, f"steppe_raid.11: missing {marker}")
    require(failures, "is_at_war = no" in don and "truce_with = ROOT" in don,
            "steppe_raid.11: Don raid peace/truce guards are incomplete")

    don_target = event_block(text, "steppe_raid.12")
    require(failures, "is_triggered_only = yes" in don_target,
            "steppe_raid.12: target response must not fire autonomously")
    require(failures, "rip_disrupt_kaffa_market_effect = yes" in don_target,
            "steppe_raid.12: a successful Don raid cannot disrupt Kaffa")
    for protection in (
        "glinski_tatar_settlement", "jagoldai_horde_settlement",
        "lipka_tatar_settlement", "zasechnaya_cherta_province",
    ):
        require(failures, don_target.count(protection) >= 2,
                f"steppe_raid.12: {protection} is not used in selection and damage")

    ottoman = event_block(text, "steppe_raid.13")
    require(failures, "tag = TUR" in ottoman and "is_subject_of = ROOT" in ottoman,
            "steppe_raid.13: Ottoman/Crimean subject scope is not enforced")
    require(failures, "FROM = {" in ottoman and "alliance_with = ROOT" in ottoman,
            "steppe_raid.13: raider validity/alliance guard is missing")
    require(failures, "ottoman_crimean_reaction_cooldown" in ottoman,
            "steppe_raid.13: reaction cooldown is missing")
    require(failures, "type = cb_insult" in ottoman and "months = 60" in ottoman,
            "steppe_raid.13: retaliation CB must be bounded to 60 months")
    require(failures, "has_casus_belli" in ottoman and "truce_with = FROM" in ottoman,
            "steppe_raid.13: duplicate-CB/truce guards are missing")
    require(failures, "declare_war_with_cb" not in ottoman,
            "steppe_raid.13: Ottoman reaction must not force an immediate war")
    require(failures, "ottoman_vassal_support" in ottoman,
            "steppe_raid.13: support-the-vassal alternative is missing")

    circassian = event_block(text, "steppe_raid.14")
    require(failures, "tag = CRI" in circassian and "circassia_area" in circassian,
            "steppe_raid.14: Crimean/Circassian geography is not enforced")
    require(failures, "steppe_raid_cooldown" in circassian
            and "id = steppe_raid.15" in circassian,
            "steppe_raid.14: cooldown or target response is missing")

    circassian_target = event_block(text, "steppe_raid.15")
    require(failures, "is_triggered_only = yes" in circassian_target
            and "FROM = { tag = CRI }" in normalized(circassian_target),
            "steppe_raid.15: only a Crimean raid may invoke the target response")
    require(failures, "circassia_area" in circassian_target
            and "rip_feed_kaffa_market_effect = yes" in circassian_target,
            "steppe_raid.15: Circassian damage/yasyr-to-Kaffa route is incomplete")

    kaffa = event_block(text, "steppe_raid.16", "province_event")
    require(failures, "province_id = 285" in kaffa,
            "steppe_raid.16: Kaffa must be province 285")
    for modifier in ("crimean_yasyr_market", "trade_route_disrupted", "kaffa_ransom_exchange"):
        require(failures, modifier in kaffa,
                f"steppe_raid.16: Kaffa policy is missing {modifier}")
    market = next((block for _, block in keyed_blocks(kaffa, "option")
                   if "crimean_yasyr_market" in block), "")
    require(failures, bool(market) and "trigger = {" in market,
            "steppe_raid.16: slave-market option is available to every owner")
    require(failures, "rip_kaffa_yasyr_market_owner_trigger = yes" in market,
            "steppe_raid.16: market owner check must use rip_kaffa_yasyr_market_owner_trigger")
    threat_triggers = read("common/scripted_triggers/rip_raid_threat_triggers.txt")
    kaffa_owner = named_block(threat_triggers, "rip_kaffa_yasyr_market_owner_trigger")
    require(failures, all(tag in kaffa_owner for tag in ("tag = GEN", "tag = CRI", "tag = TUR"))
            and "has_reform = steppe_horde" in kaffa_owner
            and "religion_group = muslim" not in kaffa_owner
            and "is_subject_of = ROOT" not in kaffa_owner,
            "rip_kaffa_yasyr_market_owner_trigger: owner bounds must exclude bare muslim group and ROOT subject scope")
    raid_oa = read("common/on_actions/RIP_shared_raid_threat_on_actions.txt")
    for hook in ("on_yearly_pulse", "on_province_owner_change", "on_reform_changed"):
        hbody = named_block(raid_oa, hook)
        require(failures, "crimean_yasyr_market" in hbody
                and "remove_province_modifier = crimean_yasyr_market" in hbody
                and "rip_kaffa_yasyr_market_owner_trigger = yes" in hbody,
                f"RIP_shared_raid_threat_on_actions.{hook}: missing crimean_yasyr_market cleanup")
    exchange = next((block for _, block in keyed_blocks(kaffa, "option")
                     if "name = kaffa_ransom_exchange" in block), "")
    require(failures, "custom_tooltip = steppe_raid.16.a.tt" in market and "duration = -1" in market
            and "custom_tooltip = steppe_raid.16.b.tt" in exchange and "duration = 3650" in exchange,
            "steppe_raid.16: the two policy duration tooltips must match their options")


def check_helpers_and_callers(failures: list[str]) -> None:
    effects = read("common/scripted_effects/00_rip_shared_effects.txt")
    feed = named_block(effects, "rip_feed_kaffa_market_effect")
    disrupt = named_block(effects, "rip_disrupt_kaffa_market_effect")
    reaction = named_block(effects, "rip_request_ottoman_crimean_reaction_effect")
    require(failures, "285 = {" in feed and "slave_trade_income" in feed,
            "Kaffa feed helper does not resolve province 285 and its owner")
    require(failures, "285 = {" in disrupt and "province_id = 285" not in disrupt,
            "Kaffa disruption helper is not callable from country scope")
    require(failures, "remove_province_modifier = crimean_yasyr_market" in disrupt
            and "name = trade_route_disrupted" in disrupt,
            "Kaffa disruption helper does not replace the market with disruption")
    require(failures, "is_subject_of = TUR" in reaction
            and "id = steppe_raid.13" in reaction,
            "Ottoman reaction helper is not gated by a Crimean subject")

    raid_mechanics = read("events/RIP_shared_steppe_RaidMechanics.txt")
    seasonal = event_block(raid_mechanics, "raid_mechanics.1")
    seasonal_norm = normalized(seasonal)
    require(failures, "is_month = 2" in seasonal_norm and "NOT = { is_month = 5 }" in seasonal_norm,
            "raid_mechanics.1: spring season must span March-May cleanly (is_month = 2 and NOT is_month = 5)")
    require(failures, "rip_raid_valid_land_target_country = yes" in seasonal_norm,
            "raid_mechanics.1: seasonal raids must gate on real map neighbor targets")
    require(failures, "id = raid_mechanics.2" in seasonal,
            "raid_mechanics.2: no caller remains in the seasonal chain")
    choose = normalized(event_block(raid_mechanics, "raid_mechanics.10"))
    require(failures, "rip_raid_target_border_is_fortified_or_watched = yes" in choose
            and "rip_raid_valid_deep_target_country = yes" in choose
            and "rip_raid_valid_yasyr_target_country = yes" in choose,
            "raid_mechanics.10: target selection and weights must respond to map defenses")
    slave = normalized(event_block(raid_mechanics, "raid_mechanics.40"))
    require(failures, "rip_feed_kaffa_market_effect = yes" in slave
            and "rip_raid_valid_yasyr_target_country = yes" in slave,
            "raid_mechanics.40: yasyr raid must target valid neighbors and feed Kaffa when licensed")
    slave_victim = normalized(event_block(raid_mechanics, "raid_mechanics.52"))
    require(failures, "NOT = { rip_raid_province_is_guarded = yes }" in slave_victim,
            "raid_mechanics.52: guarded frontier provinces must resist yasyr depopulation")
    marsh = normalized(event_block(raid_mechanics, "raid_mechanics.43"))
    require(failures, "rip_raid_valid_land_target_country = yes" in marsh
            and "rip_raid_threat_raise_effect = yes" in marsh,
            "raid_mechanics.43: marsh raids must strike actual frontier neighbors")
    retaliate = normalized(event_block(raid_mechanics, "raid_mechanics.61"))
    require(failures, "rip_raid_can_counter_raid_country = yes" in retaliate,
            "raid_mechanics.61: counter-raids must require an offending border neighbor")
    ambush_win = normalized(event_block(raid_mechanics, "raid_mechanics.51"))
    fortify_ev = normalized(event_block(raid_mechanics, "raid_mechanics.60"))
    require(failures, "rip_border_readiness" in ambush_win and "rip_border_readiness" in fortify_ev,
            "raid_mechanics.51/.60: frontier defense outcomes must feed Border Watch readiness")
    chaiky = event_block(raid_mechanics, "raid_mechanics.42")
    require(failures, "any_known_country" in chaiky and "random_known_country" in chaiky,
            "raid_mechanics.42: maritime raids are incorrectly limited to land neighbors")
    require(failures, "is_chaiky_raid_target = yes" in chaiky
            and "rip_request_ottoman_crimean_reaction_effect = yes" in chaiky,
            "raid_mechanics.42: valid target/reaction wiring is incomplete")

    zaz_effects = read("common/scripted_effects/zaz_effects.txt")
    chaiky_effect = named_block(zaz_effects, "zaz_chaiky_raid_effect")
    require(failures, "rip_request_ottoman_crimean_reaction_effect = yes" in chaiky_effect,
            "Zaporozhian chaiky success does not request an Ottoman reaction")
    require(failures, "rip_disrupt_kaffa_market_effect" not in chaiky_effect,
            "A raid on Constantinople incorrectly disrupts Kaffa unconditionally")

    het = read("events/RIP_HET_HetmanateCossackRaids.txt")
    require(failures, het.count("rip_request_ottoman_crimean_reaction_effect = yes") >= 2,
            "Hetmanate Ottoman/Crimean raid paths are not wired to the reaction")
    require(failures, normalized(het).count("limit = { owns = 285 }") >= 2,
            "Hetmanate Kaffa disruption is not guarded by actual target ownership")


def unpaused_raid_choices(text: str, event_id: str) -> list[str]:
    """Options reachable from event_id that end without recent_raid_cooldown.

    An option settles the pause itself or hands the raid to follow-up events
    whose options all settle it. raid_mechanics.2 only reports on scouting and
    never ends a raid, so it cannot carry the pause.
    """
    gaps: list[str] = []
    for _, option in keyed_blocks(event_block(text, event_id), "option"):
        if "name = recent_raid_cooldown" in option:
            continue
        followups = [
            ident for ident in re.findall(r"\bid = (raid_mechanics\.\d+)", option)
            if ident != "raid_mechanics.2"
        ]
        if not followups:
            gaps.append(scalar(option, "name") or event_id)
            continue
        for ident in followups:
            gaps.extend(unpaused_raid_choices(text, ident))
    return sorted(set(gaps))


def check_raid_season_pause(failures: list[str]) -> None:
    text = read("events/RIP_shared_steppe_RaidMechanics.txt")
    trigger = named_block(event_block(text, "raid_mechanics.1"), "trigger")
    require(failures, "has_country_modifier = recent_raid_cooldown" in trigger,
            "raid_mechanics.1: seasonal raid ignores the shared pause")
    gaps = unpaused_raid_choices(text, "raid_mechanics.1")
    require(failures, not gaps,
            f"raid_mechanics.1: choices that skip the shared raid pause: {gaps}")

    pause = "name = recent_raid_cooldown"
    planted = text.replace(pause, "name = planted_gap")
    require(failures, {"raid_mechanics.1.c", "raid_mechanics.10.e"}
            <= set(unpaused_raid_choices(planted, "raid_mechanics.1")),
            "raid pause check does not catch a stay-home or cancelled raid")

    horde = read("events/RIP_shared_steppe_SteppeRaiding.txt")
    gaps = horde_pause_gaps(horde)
    require(failures, not gaps, f"horde raids outside the shared pause: {gaps}")
    planted_gaps = horde_pause_gaps(horde.replace(pause, "name = planted_gap").replace(
        "has_country_modifier = recent_raid_cooldown", "has_country_modifier = planted_gap"))
    require(failures, {"steppe_raid.1.a", "steppe_raid.1.b", "steppe_raid.14.a",
                       "steppe_raid.14.b", "steppe_raid.1 trigger recent_raid_cooldown",
                       "steppe_raid.14 trigger recent_raid_cooldown"} <= set(planted_gaps),
            "raid pause check does not catch a horde chain that leaves the pause")


def horde_pause_gaps(text: str) -> list[str]:
    """Where the horde raid openers ignore or fail to start the shared pause."""
    gaps: list[str] = []
    for event_id in ("steppe_raid.1", "steppe_raid.14"):
        block = event_block(text, event_id)
        trigger = normalized(next(field for key, field in event_fields(block) if key == "trigger"))
        for modifier in ("recent_raid_cooldown", "spring_raid_season"):
            if f"NOT = {{ has_country_modifier = {modifier} }}" not in trigger:
                gaps.append(f"{event_id} trigger {modifier}")
        for _, option in keyed_blocks(block, "option"):
            if "name = recent_raid_cooldown" not in option:
                # The option's own name comes first; modifier names follow it.
                gaps.append(scalar(option, "name") or event_id)
    return gaps


RAID_REWARD_FILES = (
    "events/RIP_shared_steppe_RaidMechanics.txt",
    "events/RIP_shared_steppe_SteppeRaiding.txt",
    "events/RIP_HET_HetmanateCossackRaids.txt",
    "common/scripted_effects/zaz_mechanics_effects.txt",
)
FLAT_REWARD = re.compile(r"\badd_treasury\s*=\s*[0-9]")


def check_raid_money_scales(failures: list[str]) -> None:
    """The design contract: raid money follows income, never flat ducats.

    Costs (negative add_treasury) stay flat. zaz_effects.txt and the Zaporozhian
    flavour events also pay for other things, so only their raid blocks are read.
    """
    blocks = {path: read(path) for path in RAID_REWARD_FILES}
    effects = read("common/scripted_effects/zaz_effects.txt")
    for name in ("zaz_successful_raid_effect", "zaz_chaiky_raid_effect"):
        blocks[name] = named_block(effects, name)
    flavour = read("events/RIP_ZAZ_ZaporizhiaFlavor.txt")
    for event_id in ("zaz_flavor.4", "zaz_flavor.10", "zaz_flavor.11"):
        blocks[event_id] = event_block(flavour, event_id)
    for name, block in blocks.items():
        require(failures, FLAT_REWARD.search(block) is None,
                f"{name}: raid reward pays flat ducats instead of a share of income")
    planted = blocks["events/RIP_shared_steppe_RaidMechanics.txt"] + "\n\tadd_treasury = 300\n"
    require(failures, FLAT_REWARD.search(planted) is not None,
            "flat raid reward check misses a planted payout")


THREAT_VICTIMS = {
    # event id -> option that is a raid getting through; True: a province is hit
    "events/RIP_shared_steppe_RaidMechanics.txt": {
        ("raid_mechanics.21", "raid_mechanics.21.a"): True,
        ("raid_mechanics.50", "raid_mechanics.50.a"): True,
        ("raid_mechanics.52", "raid_mechanics.52.a"): True,
        ("raid_mechanics.53", "raid_mechanics.53.a"): True,
    },
    "events/RIP_shared_steppe_SteppeRaiding.txt": {
        ("steppe_raid.2", "steppe_raid.2.b"): True,
        ("steppe_raid.7", "steppe_raid.7.a"): True,
        ("steppe_raid.12", "steppe_raid.12.b"): True,
        ("steppe_raid.15", "steppe_raid.15.b"): True,
    },
    "events/RIP_HET_HetmanateCossackRaids.txt": {
        ("het_cossack_raids.2", "het_cossack_raids.2.a"): False,
        ("het_cossack_raids.2", "het_cossack_raids.2.b"): False,
        ("het_cossack_raids.3", "het_cossack_raids.3.a"): True,
    },
}
THREAT_DEFENCES = {
    ("raid_mechanics.1", "raid_mechanics.1.c"): "rip_raid_threat_ease_effect",
    ("raid_mechanics.51", "raid_mechanics.51.a"): "rip_raid_threat_ease_effect",
    ("raid_mechanics.60", "raid_mechanics.60.a"): "rip_raid_threat_fortify_effect",
    ("raid_mechanics.60", "raid_mechanics.60.b"): "rip_raid_threat_ease_effect",
}


def raid_option(text: str, event_id: str, name: str) -> str:
    return next(block for _, block in keyed_blocks(event_block(text, event_id), "option")
                if scalar(block, "name") == name)


def threat_hook_gaps(text: str, options: dict[tuple[str, str], bool]) -> list[str]:
    gaps = []
    for (event_id, name), hits_province in options.items():
        body = normalized(raid_option(text, event_id, name))
        raised = body.find("rip_raid_threat_raise_effect = yes")
        if raised < 0:
            gaps.append(f"{name}: threat does not rise")
        scarred = body.find("rip_raid_threat_scar_effect = yes")
        if hits_province and not 0 <= scarred < raised:
            gaps.append(f"{name}: the raided province is not scarred before the rise")
    return gaps


def check_raid_threat(failures: list[str]) -> None:
    for path, options in THREAT_VICTIMS.items():
        text = read(path)
        for gap in threat_hook_gaps(text, options):
            require(failures, False, gap)
        planted = text.replace("rip_raid_threat_raise_effect = yes", "planted = yes")
        require(failures, len(threat_hook_gaps(planted, options)) >= len(options),
                f"{path}: threat check misses a raid that never raises the threat")

    mechanics = read("events/RIP_shared_steppe_RaidMechanics.txt")
    for (event_id, name), effect in THREAT_DEFENCES.items():
        require(failures, f"{effect} = yes" in raid_option(mechanics, event_id, name),
                f"{name}: defence investment does not lower the threat")

    effects = read("common/scripted_effects/rip_raid_threat_effects.txt")
    triggers = read("common/scripted_triggers/rip_raid_threat_triggers.txt")
    names = re.findall(r"(?m)^(rip_raid_\w+)\s*=\s*\{", effects + "\n" + triggers)
    require(failures, len(names) == len(set(names)),
            f"raid threat: definitions repeated: {sorted(n for n in set(names) if names.count(n) > 1)}")
    require(failures, not re.search(r"\belse(_if)?\s*=", normalized(effects)),
            "raid threat effects must use separate if blocks (else drops effects in 1.37.5)")
    scar = normalized(named_block(effects, "rip_raid_threat_scar_effect"))
    require(failures, scar.count("NOT = { rip_raid_province_is_guarded = yes }") == 3,
            "raid threat: a guarded province must not take the extra devastation")
    for tier, damage in (("low", 3), ("medium", 6), ("high", 10)):
        require(failures,
                f"owner = {{ has_country_modifier = rip_raid_threat_{tier} }} }} add_devastation = {damage}"
                in scar, f"raid threat: {tier} tier damage differs from the documented {damage}")
    refresh = normalized(named_block(effects, "rip_raid_threat_refresh_effect"))
    require(failures, "set_variable = { which = rip_raid_threat value = 6 }" in refresh,
            "raid threat is not capped at 6")
    for tier in ("low", "medium", "high"):
        require(failures,
                f"remove_country_modifier = rip_raid_threat_{tier}" in refresh
                and f"add_country_modifier = {{ name = rip_raid_threat_{tier} duration = -1 }}" in refresh,
                f"raid threat: tier modifier {tier} is not refreshed")
        require(failures, re.search(rf"(?m)^rip_raid_threat_{tier}\s*=\s*\{{",
                                    read("common/event_modifiers/rip_raid_threat_modifiers.txt")),
                f"raid threat: modifier {tier} is not defined")
    yearly = normalized(named_block(effects, "rip_raid_threat_yearly_effect"))
    require(failures, "limit = { has_country_flag = rip_raid_threat_tracked }" in yearly
            and yearly.count("subtract_variable = { which = rip_raid_threat value = 1 }") == 3,
            "raid threat: yearly decay must be 1, plus patrols, plus a frontier fort")
    require(failures, "rip_raid_threat_yearly_effect = yes" in named_block(
        read("common/on_actions/RIP_shared_raid_threat_on_actions.txt"), "on_yearly_pulse"),
        "raid threat: yearly decay is never called")

    english = read("localisation/RIP_shared_steppe_raids_l_english.yml")
    for key in ("rip_raid_threat_low", "rip_raid_threat_medium", "rip_raid_threat_high"):
        require(failures, f" {key}:" in english and f" desc_{key}:" in english,
                f"raid threat: missing English text for {key}")
    for key in ("raise", "ease", "fortify"):
        require(failures, f" rip_raid_threat_{key}_tt:" in english,
                f"raid threat: missing tooltip for {key}")


def check_het_raid_spoils(failures: list[str]) -> None:
    """One launched Hetmanate raid must settle its spoils exactly once."""
    text = read("events/RIP_HET_HetmanateCossackRaids.txt")
    organize = event_block(text, "het_cossack_raids.1")
    raid_options = [
        block for _, block in keyed_blocks(organize, "option")
        if "name = het_successful_raid" in block
    ]
    require(failures, len(raid_options) == 3,
            "het_cossack_raids.1: expected three launched-raid options")
    for block in raid_options:
        require(failures, block.count("set_country_flag = het_raid_spoils_pending") == 1
                and block.count("id = het_cossack_raids.6") == 1,
                "het_cossack_raids.1: a launched raid must queue exactly one spoils event")
    cancel = next((block for _, block in keyed_blocks(organize, "option")
                   if "het_cossack_raids.1.cancel" in block), "")
    require(failures, bool(cancel) and "het_raid_spoils_pending" not in cancel
            and "het_cossack_raids.6" not in cancel,
            "het_cossack_raids.1: cancelled raid must not grant spoils")

    spoils = event_block(text, "het_cossack_raids.6")
    require(failures, "is_triggered_only = yes" in spoils
            and "mean_time_to_happen" not in spoils,
            "het_cossack_raids.6: spoils must not repeat on MTTH")
    require(failures, "has_country_modifier = het_successful_raid" not in spoils,
            "het_cossack_raids.6: two-year modifier must not act as a reward entitlement")
    trigger = named_block(spoils, "trigger")
    immediate = named_block(spoils, "immediate")
    require(failures, "has_country_flag = het_raid_spoils_pending" in trigger
            and "clr_country_flag = het_raid_spoils_pending" in immediate,
            "het_cossack_raids.6: pending spoils entitlement is not consumed")


def check_policy_and_cooldowns(failures: list[str]) -> None:
    missions = read("missions/Zaporozhie_Missions.txt")
    slave_trade = named_block(missions, "ZAZ_TUR_slave_trade")
    require(failures, "province_id = 285" in slave_trade and "286 = {" not in slave_trade,
            "ZAZ_TUR_slave_trade: mission still targets Azov instead of Kaffa")
    effect = named_block(slave_trade, "effect")
    require(failures, "remove_province_modifier = crimean_yasyr_market" in effect
            and "name = kaffa_ransom_exchange" in effect,
            "ZAZ_TUR_slave_trade: anti-slave policy does not replace the Kaffa market")

    decisions = read("decisions/ZaporizhiaDecisions.txt")
    for decision, flag, days in (
        ("zaz_great_raid", "great_raid_recent", "1825"),
        ("zaz_chaiky_raid", "chaiky_raid_recent", "1825"),
        ("zaz_liberate_slaves", "liberated_slaves_recent", "3650"),
    ):
        block = named_block(decisions, decision)
        require(failures, f"NOT = {{ has_country_flag = {flag} }}" in block
                and "had_country_flag = {" in block and f"days = {days}" in block,
                f"{decision}: reusable flag cooldown is not age-gated correctly")

    het = named_block(
        read("decisions/HetmanateCossackRaids.txt"), "het_deep_penetration_raid"
    )
    require(failures, "NOT = { has_country_flag = het_deep_raid_cooldown }" in het
            and "had_country_flag = {" in het and "days = 1825" in het,
            "het_deep_raid: reusable flag cooldown is not age-gated correctly")


def check_localisation_and_docs(failures: list[str]) -> None:
    loc = read("localisation/RIP_shared_steppe_raids_l_english.yml")
    for event_id, options in ((11, "ab"), (12, "ab"), (13, "abc"),
                              (14, "ab"), (15, "ab"), (16, "ab")):
        for suffix in ("t", "d", *options):
            key = f"steppe_raid.{event_id}.{suffix}:"
            require(failures, key in loc, f"missing English localisation {key}")
    for key in (
        "ottoman_crimean_reaction_cooldown:", "kaffa_ransom_exchange:",
        "desc_kaffa_ransom_exchange:",
        "steppe_raid.1.d_haji:", "steppe_raid.4.b.tt:", "steppe_raid.16.a.tt:", "steppe_raid.16.b.tt:",
    ):
        require(failures, key in loc, f"missing English localisation {key}")

    doc = read("docs/STEPPE_RAIDING_SYSTEM.md")
    future_match = re.search(r"(?is)## Ідеї майбутніх розширень(.*)", doc)
    future = future_match.group(1) if future_match else ""
    require(failures, bool(future_match), "STEPPE_RAIDING_SYSTEM: Future section is missing")
    for completed in ("ринок Кафи", "донськ", "черкес", "османська відповідь"):
        require(failures, completed.lower() not in future.lower(),
                f"STEPPE_RAIDING_SYSTEM: completed feature remains FUTURE: {completed}")
    require(failures, "localisation/RIP_shared_steppe_raids_l_english.yml" in doc,
            "STEPPE_RAIDING_SYSTEM: localisation path is stale")
    require(failures, "Єдисан (`282`)" in doc and "Яїк (`474`)" in doc,
            "STEPPE_RAIDING_SYSTEM: corrected migration IDs are not documented")


def check_sich_monument_modifiers(failures: list[str]) -> None:
    sich = read("common/great_projects/RIP_ZAZ_great_projects.txt")
    for hook in ("on_built", "on_upgraded"):
        require(failures, hook in sich, f"RIP_ZAZ_great_projects: missing {hook}")
    for eid in ("zaz_monument.1", "zaz_monument.2", "zaz_monument.3"):
        require(failures, f"is_cossack_polity = yes" in sich and eid in sich,
                f"RIP_ZAZ_great_projects: {eid} must be gated on Cossack polities")

    sich_ev = read("events/RIP_ZAZ_ZaporozhianSich.txt")
    require(failures, "UNVERIFIED IN GAME" not in sich_ev,
            "RIP_ZAZ_ZaporozhianSich: stale UNVERIFIED IN GAME comment remains")
    for eid in ("zaz_monument.1", "zaz_monument.2", "zaz_monument.3"):
        blk = event_block(sich_ev, eid)
        require(failures, "is_cossack_polity = yes" in blk and "tag = ZAZ" in blk and "tag = HET" in blk,
                f"{eid}: trigger must restrict monument modifiers to Cossack polities")

    zaz_oa = read("common/on_actions/RIP_ZAZ_on_actions.txt")
    for hook in ("on_yearly_pulse", "on_province_owner_change"):
        hbody = named_block(zaz_oa, hook)
        for mod in ("zaz_cossack_democracy", "zaz_chaiky_fleet_active", "zaz_taxes"):
            require(failures, f"remove_country_modifier = {mod}" in hbody,
                    f"RIP_ZAZ_on_actions.{hook}: missing cleanup for {mod}")
    yearly = named_block(zaz_oa, "on_yearly_pulse")
    require(failures, "has_great_project = { type = zaporozhian_sich tier = 0 }" in yearly
            and "has_great_project = { type = zaporozhian_sich tier = 2 }" in yearly
            and "has_great_project = { type = zaporozhian_sich tier = 3 }" in yearly,
            "RIP_ZAZ_on_actions.on_yearly_pulse: missing tier-matched zaporozhian_sich checks")


def check_crimean_protection(failures: list[str]) -> None:
    events = read("events/RIP_CRI_OttomanProtection.txt")
    offer = event_block(events, "rip_cri_protection.1")
    response = event_block(events, "rip_cri_protection.2")
    gate = read("common/scripted_triggers/rip_crimean_protection_triggers.txt")
    require(failures, "NOT = { has_country_flag = rip_cri_protection_offered }" in offer
            and "set_country_flag = rip_cri_protection_offered" in offer,
            "Ottoman protection offer must run at most once")
    require(failures, "CRI = { country_event = { id = rip_cri_protection.2 } }" in offer
            and "is_triggered_only = yes" in response,
            "Ottoman offer must route the answer to Crimea")
    require(failures, "trigger = { rip_cri_ottoman_protection_possible = yes }" in response
            and "create_march = CRI" in response and "else = { vassalize = CRI }" in response
            and "name = rip_cri_protection.2.b" in response and "cede_province" not in response,
            "Crimea must be able to decline and either agreement must preserve titles to provinces")
    require(failures, "owned_by = CRI controlled_by = CRI" in gate
            and "owned_by = TUR controlled_by = TUR" in gate,
            "Ottoman protection must accept Crimean or Ottoman control of Kefe")


def main() -> int:
    failures: list[str] = []
    check_core_cycle(failures)
    check_new_chains(failures)
    check_helpers_and_callers(failures)
    check_raid_season_pause(failures)
    check_raid_money_scales(failures)
    check_raid_threat(failures)
    check_het_raid_spoils(failures)
    check_policy_and_cooldowns(failures)
    check_localisation_and_docs(failures)
    check_sich_monument_modifiers(failures)
    check_crimean_protection(failures)

    if failures:
        print("Steppe expansion contract failures:")
        for failure in failures:
            print(f"  {failure}")
        return 1

    print("Don/Circassian raids, Ottoman reaction, and Kaffa market contracts hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
