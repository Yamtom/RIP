"""Exercise diaspora unlock, layout changes and save migration against script fixtures."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field

from check_religion_settlement import parse
from clausewitz_testlib import named_block, read

TRIGGERS = dict(parse(read("common/scripted_triggers/rip_diaspora_triggers.txt")))
EFFECTS = dict(parse(read("common/scripted_effects/rip_diaspora_mission_layout_effects.txt")))
EFFECTS.update(parse(read("common/scripted_effects/rip_diaspora_mission_sync_generated.txt")))
MISSIONS = read("missions/zzzzzzz_RuthenianDiaspora_Missions.txt")
UNLOCK_EVENT = read("events/RIP_shared_ruthenian_DiasporaMissionUnlock.txt")
EVENT_TRIGGER = dict(parse(named_block(UNLOCK_EVENT, "trigger")))["trigger"]
EVENT_IMMEDIATE = dict(parse(named_block(UNLOCK_EVENT, "immediate")))["immediate"]
LAYOUT_FLAGS = {
    f"rip_diaspora_layout_{name}" for name in ("compact", "short", "medium", "regular", "deep")
}
ROOTS = {
    "rip_diaspora_layout_regular": "rip_diaspora_root",
    "rip_diaspora_layout_short": "rip_diaspora_root_kyiv",
    "rip_diaspora_layout_medium": "rip_diaspora_root_mid",
    "rip_diaspora_layout_compact": "rip_diaspora_root_compact",
    "rip_diaspora_layout_deep": "rip_diaspora_root_deep",
}
TARGET_REGIONS = {value for key, value in dict(TRIGGERS["rip_diaspora_target_colonial_province"])["OR"]
                  if key == "colonial_region"}


@dataclass
class Partner:
    regions: set[str] = field(default_factory=set)
    mainland: set[str] = field(default_factory=set)
    colonial: bool = False
    same_country: bool = False
    opinion: int = 100
    overlord_opinion: int = 100


@dataclass
class Country:
    tag: str = "KIE"
    eligible: bool = True
    rank: int = 2
    year: int = 1600
    total_dev: int = 100
    random_map: bool = False
    subject: bool = False
    port: bool = True
    colonists: int = 0
    circumnavigation: bool = False
    institutions: set[str] = field(default_factory=set)
    ideas: set[str] = field(default_factory=set)
    colonial_regions: set[str] = field(default_factory=set)
    mainland_regions: set[str] = field(default_factory=set)
    subject_colony: bool = False
    partners: list[Partner] = field(default_factory=list)
    zaz_origin: bool = False
    prl_origin: bool = False
    course_chosen: bool = False
    flags: set[str] = field(default_factory=set)
    completed: set[str] = field(default_factory=set)
    available: set[str] = field(default_factory=set)
    swaps: int = 0


def partner_gate(items, partner, threshold, mode="AND", scope="partner"):
    results = []
    for key, value in items:
        if key in ("AND", "OR"):
            result = partner_gate(value, partner, threshold, key, scope)
        elif key == "NOT":
            result = not partner_gate(value, partner, threshold, "AND", scope)
        elif key == "is_colonial_nation":
            result = partner.colonial == (value == "yes")
        elif key == "tag":
            assert value == "ROOT"
            result = partner.same_country
        elif key == "has_opinion":
            assert dict(value) == {"who": "ROOT", "value": "$THRESHOLD$"}
            opinion = partner.overlord_opinion if scope == "overlord" else partner.opinion
            result = opinion >= threshold
        elif key == "overlord":
            result = partner_gate(value, partner, threshold, "AND", "overlord")
        else:
            raise AssertionError(f"Unsupported partner trigger: {key}")
        results.append(result)
    return any(results) if mode == "OR" else all(results)


def condition(key, value, country):
    if key in ("AND", "OR"):
        results = [condition(k, v, country) for k, v in value]
        return any(results) if key == "OR" else all(results)
    if key == "NOT":
        return not gate(value, country)
    if key == "rip_diaspora_metropole":
        return country.eligible and country.tag not in ("ZLK", "SRK")
    if key == "rip_diaspora_mainland_partner_trigger":
        fields = dict(value)
        wedge = fields["WEDGE"]
        threshold = int(fields["THRESHOLD"])
        return any(
            wedge in partner.mainland and not partner.same_country and partner.opinion >= threshold
            for partner in country.partners
        )
    if key in TRIGGERS:
        assert value == "yes", (key, value)
        return gate(TRIGGERS[key], country)
    if key == "tag":
        return country.tag == value
    if key == "zaz_has_legacy_missions":
        return country.tag == "ZAZ" or (country.tag == "HET" and country.zaz_origin)
    if key == "prl_has_legacy_missions":
        return country.tag == "PRL" or (country.tag == "HET" and country.prl_origin)
    if key == "zaz_rada_course_open":
        return not country.course_chosen
    if key == "government_rank":
        return country.rank >= int(value)
    if key == "map_setup":
        assert value == "map_setup_random"
        return country.random_map
    if key == "has_institution":
        return value in country.institutions
    if key == "is_subject":
        return country.subject == (value == "yes")
    if key == "has_country_flag":
        if value == "circumnavigation_done":
            return country.circumnavigation or value in country.flags
        return value in country.flags
    if key == "is_year":
        return country.year >= int(value)
    if key == "total_development":
        return country.total_dev >= int(value)
    if key == "mission_completed":
        return value in country.completed
    if key == "has_mission":
        return value in country.available
    if key == "num_of_colonists":
        return country.colonists >= int(value)
    if key == "has_idea_group":
        return value in country.ideas
    if key == "any_subject_country":
        assert value == [("is_colonial_nation", "yes")]
        return country.subject_colony
    if key == "any_owned_province":
        if value == [("has_port", "yes")]:
            return country.port
        if value == [("rip_diaspora_target_colonial_province", "yes")]:
            return bool(TARGET_REGIONS & country.colonial_regions)
        return bool(country.mainland_regions)
    if key == "any_country":
        fields = dict(value)
        assert dict(fields["rip_diaspora_colonial_partner_relations"]) == {"THRESHOLD": "100"}
        assert fields["any_owned_province"] == [("rip_diaspora_target_colonial_province", "yes")]
        return any(
            TARGET_REGIONS.intersection(partner.regions)
            and partner_gate(TRIGGERS["rip_diaspora_colonial_partner_relations"], partner, 100)
            for partner in country.partners
        )
    raise AssertionError(f"Unsupported fixture trigger: {key}")


def gate(items, country):
    return all(condition(key, value, country) for key, value in items)


def execute(items, country):
    for key, value in items:
        if key == "if":
            limit = next(v for k, v in value if k == "limit")
            if gate(limit, country):
                execute([(k, v) for k, v in value if k != "limit"], country)
        elif key in EFFECTS:
            assert value == "yes"
            execute(EFFECTS[key], country)
        elif key == "set_country_flag":
            country.flags.add(value)
        elif key == "clr_country_flag":
            country.flags.discard(value)
        elif key == "swap_non_generic_missions":
            assert value == "yes"
            country.swaps += 1
            country.available.difference_update(ROOTS.values())
            if "rip_diaspora_unlocked" in country.flags:
                country.available.add(ROOTS[layout(country)])
        elif key == "complete_mission":
            reward = named_block(named_block(MISSIONS, value), "effect")
            guarded = dict(parse(reward))["effect"]
            assert len(guarded) == 1 and guarded[0][0] == "if", value
            limit = next(v for k, v in guarded[0][1] if k == "limit")
            assert not gate(limit, country), f"{value}: migration would pay the reward twice"
            country.completed.add(value)
        else:
            raise AssertionError(f"Unsupported fixture effect: {key}")


def pulse(country):
    execute(EFFECTS["rip_diaspora_refresh_missions_effect"], country)
    if gate(EVENT_TRIGGER, country):
        execute(EVENT_IMMEDIATE, country)


def layout(country):
    selected = country.flags & LAYOUT_FLAGS
    assert len(selected) == 1, selected
    return next(iter(selected))


def check_unlock():
    fresh = Country()
    pulse(fresh)
    assert "rip_diaspora_unlocked" not in fresh.flags and not (fresh.flags & LAYOUT_FLAGS)
    assert fresh.swaps == 0
    pulse(fresh)
    assert fresh.swaps == 0, "an unchanged country must not rebuild each month"
    fresh.institutions.add("new_world_i")
    pulse(fresh)
    assert "rip_diaspora_unlocked" not in fresh.flags and fresh.swaps == 0

    old_tree = Country(available={"rip_diaspora_root_kyiv"})
    pulse(old_tree)
    assert "rip_diaspora_unlocked" not in old_tree.flags
    assert "rip_diaspora_root_kyiv" not in old_tree.available and old_tree.swaps == 1
    pulse(old_tree)
    assert old_tree.swaps == 1

    variants = [
        {"colonists": 1},
        {"ideas": {"exploration_ideas"}},
        {"ideas": {"expansion_ideas"}},
        {"colonial_regions": {"colonial_canada"}},
        {"subject_colony": True},
        {"partners": [Partner(regions={"colonial_brazil"})]},
    ]
    for route in variants:
        country = Country(institutions={"new_world_i"}, **route)
        pulse(country)
        assert "rip_diaspora_unlocked" in country.flags and layout(country) == "rip_diaspora_layout_short"
        assert country.swaps == 1
        country.institutions.clear()
        country.colonists = 0
        country.ideas.clear()
        country.colonial_regions.clear()
        country.subject_colony = False
        country.partners.clear()
        pulse(country)
        assert "rip_diaspora_unlocked" in country.flags and country.swaps == 1

    for overrides in (
        {"institutions": set()},
        {"port": False},
        {"subject": True},
        {"rank": 1},
        {"eligible": False},
        {"random_map": True},
        {"tag": "ZLK"},
    ):
        args = {"institutions": {"new_world_i"}, "colonists": 1}
        args.update(overrides)
        country = Country(**args)
        pulse(country)
        assert "rip_diaspora_unlocked" not in country.flags, overrides

    region = {"colonial_canada"}
    for partner, expected in (
        (Partner(regions=region, opinion=100), True),
        (Partner(regions=region, opinion=99), False),
        (Partner(regions=region, same_country=True, opinion=200), False),
        (Partner(regions=region, colonial=True), True),
        (Partner(regions=region, colonial=True, opinion=99), False),
        (Partner(regions=region, colonial=True, overlord_opinion=99), False),
        (Partner(regions={"colonial_mexico"}, opinion=200), False),
    ):
        country = Country(institutions={"new_world_i"}, partners=[partner])
        pulse(country)
        assert ("rip_diaspora_unlocked" in country.flags) == expected, partner

    original_partner = dict(TRIGGERS["rip_diaspora_colonial_partner_trigger"])["any_country"]
    assert dict(dict(original_partner)["rip_diaspora_colonial_partner_relations"]) == {
        "THRESHOLD": "$THRESHOLD$"
    }


def check_progress_and_layout_changes():
    country = Country(
        tag="KRU",
        flags={"rip_diaspora_root_flag", "rip_colonize_canada_flag", "rip_diaspora_usa_settlers_flag"},
        completed={"rip_diaspora_root_kyiv", "rip_colonize_canada_kyiv", "rip_diaspora_usa_settlers_kyiv"},
    )
    pulse(country)
    assert layout(country) == "rip_diaspora_layout_medium"
    for mission in ("rip_diaspora_root_mid", "rip_colonize_canada_mid", "rip_diaspora_usa_settlers_mid"):
        assert mission in country.completed
    assert country.swaps == 1
    before = deepcopy(country)
    pulse(country)
    assert country == before

    country.tag, country.zaz_origin, country.course_chosen = "HET", True, True
    pulse(country)
    assert layout(country) == "rip_diaspora_layout_deep" and country.swaps == 2
    assert {"rip_diaspora_root_deep", "rip_colonize_canada_deep",
            "rip_diaspora_usa_settlers_deep"} <= country.completed
    country.tag, country.course_chosen = "ZAZ", False
    pulse(country)
    assert layout(country) == "rip_diaspora_layout_short" and country.swaps == 3
    country.course_chosen = True
    pulse(country)
    assert layout(country) == "rip_diaspora_layout_regular" and country.swaps == 4
    assert {"rip_diaspora_root", "rip_colonize_canada", "rip_diaspora_usa_settlers"} <= country.completed
    before = deepcopy(country)
    pulse(country)
    assert country == before


def check_visibility():
    country = Country(institutions={"new_world_i"}, colonists=1)
    pulse(country)
    assert "rip_diaspora_unlocked" in country.flags
    assert not any(f.startswith("rip_diaspora_vis_") for f in country.flags), country.flags

    country.flags.add("rip_diaspora_root_flag")
    pulse(country)
    assert "rip_diaspora_vis_overseas_direct" in country.flags
    assert "rip_diaspora_vis_overseas_settlers" not in country.flags
    assert "rip_diaspora_vis_mainland_direct" not in country.flags
    swaps_now = country.swaps
    pulse(country)
    assert country.swaps == swaps_now

    country.partners.append(Partner(regions={"colonial_brazil"}, opinion=100))
    country.total_dev = 500
    country.year = 1800
    country.flags.update({"rip_diaspora_usa_flag", "rip_grey_wedge_flag"})
    pulse(country)
    for vis in (
        "rip_diaspora_vis_overseas_settlers",
        "rip_diaspora_vis_mainland_direct",
        "rip_diaspora_vis_lysianskyi",
        "rip_diaspora_vis_finale",
    ):
        assert vis in country.flags, (vis, country.flags)
    assert country.swaps == swaps_now + 1
    pulse(country)
    assert country.swaps == swaps_now + 1


def main():
    on_actions = read("common/on_actions/RIP_shared_diaspora_on_actions.txt")
    assert "rip_diaspora_refresh_missions_effect = yes" in on_actions
    assert "rip_diaspora_mission_unlock.1" in on_actions
    assert ("has_institution", "new_world_i") in EVENT_TRIGGER
    assert "has_institution" not in read("common/scripted_effects/rip_diaspora_mission_layout_effects.txt")
    check_unlock()
    check_visibility()
    check_progress_and_layout_changes()
    print("DIASPORA LIFECYCLE PASS: colonial eligibility, one-time refresh, lineage changes and reward-safe migration (script fixtures)")


if __name__ == "__main__":
    main()
