"""Static contracts for Ottoman AI campaigns toward Hungary and Moldavia."""
from __future__ import annotations

import re

from clausewitz_testlib import matching_brace, named_block, read


EVENTS = read("events/RIP_TUR_DanubeCampaigns.txt")


def event_block(event_id: str) -> str:
    match = re.search(rf"(?m)^\s*id\s*=\s*{re.escape(event_id)}\s*$", EVENTS)
    if not match:
        raise AssertionError(f"missing event {event_id}")
    start = EVENTS.rfind("country_event", 0, match.start())
    opening = EVENTS.index("{", start)
    return EVENTS[start : matching_brace(EVENTS, opening) + 1]


def check_hungarian_campaign() -> None:
    event = event_block("rip_tur_danube.1")
    trigger = named_block(event, "trigger")
    assert "tag = TUR" in trigger and "is_year = 1521" in trigger
    assert "NOT = { is_year = 1541 }" in trigger
    assert "is_subject = no" in trigger and "num_of_cities = 25" in trigger
    assert "owns = 153" in trigger and "is_neighbor_of = HUN" in trigger
    assert "153 = { add_permanent_claim = ROOT }" in event
    assert "target = HUN" in event and "type = cb_ottoman_subjugation_war" in event
    assert "HUN = { set_country_flag = got_invasion_cb_fabricated_by_@ROOT }" in event
    assert "who = HUN" in event and "declare_war_with_cb" in event


def check_moldavian_campaign() -> None:
    event = event_block("rip_tur_danube.2")
    trigger = named_block(event, "trigger")
    assert "tag = TUR" in trigger and "is_year = 1538" in trigger
    assert "NOT = { is_year = 1565 }" in trigger
    assert "is_subject = no" in trigger and "is_neighbor_of = MOL" in trigger
    assert "owns = 268" in trigger and "num_of_cities = 20" in trigger
    assert "moldavia_area =" in event and "add_permanent_claim = ROOT" in event
    assert "target = MOL" in event and "type = cb_ottoman_subjugation_war" in event
    assert "MOL = { set_country_flag = got_invasion_cb_fabricated_by_@ROOT }" in event
    assert "who = MOL" in event and "declare_war_with_cb" in event


def check_localisation() -> None:
    keys = {
        "rip_tur_danube.1.t",
        "rip_tur_danube.1.d",
        "rip_tur_danube.1.a",
        "rip_tur_danube.1.b",
        "rip_tur_danube.2.t",
        "rip_tur_danube.2.d",
        "rip_tur_danube.2.a",
        "rip_tur_danube.2.b",
    }
    for language in ("english", "french", "german", "spanish"):
        text = read(f"localisation/RIP_TUR_danube_campaigns_l_{language}.yml")
        found = set(re.findall(r"(?m)^\s*([a-z0-9_.]+):0", text))
        assert keys <= found, f"{language}: missing {sorted(keys - found)}"


def main() -> int:
    try:
        check_hungarian_campaign()
        check_moldavian_campaign()
        check_localisation()
    except (AssertionError, KeyError, ValueError) as error:
        print(f"Ottoman Danube campaign contract failed: {error!r}")
        return 1
    print("OTTOMAN DANUBE CAMPAIGNS PASS: Hungarian and Moldavian CB routes and EFIGS localization")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
