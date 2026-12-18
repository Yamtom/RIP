"""Static contracts for the dynamic Astrakhan and Great Horde history events."""
from __future__ import annotations

import re
import sys

from clausewitz_testlib import matching_brace, named_block, read


EVENTS = read("events/RIP_shared_volga_history.txt")


def event_block(event_id: str) -> str:
    match = re.search(rf"(?m)^\s*id\s*=\s*{re.escape(event_id)}\s*$", EVENTS)
    if not match:
        raise AssertionError(f"missing event {event_id}")
    start = EVENTS.rfind("country_event", 0, match.start())
    opening = EVENTS.index("{", start)
    return EVENTS[start : matching_brace(EVENTS, opening) + 1]


def check_astrakhan_restoration() -> None:
    event = event_block("rip_volga_history.1")
    trigger = named_block(event, "trigger")
    assert "tag = CRI" in trigger and "is_year = 1489" in trigger
    assert "NOT = { is_year = 1556 }" in trigger
    assert "NOT = { exists = AST }" in trigger
    assert "owned_by = ROOT" in trigger and "is_core = AST" in trigger
    assert "464 = { add_core = AST }" in event and "release = AST" in event
    assert "set_country_flag = rip_volga_history_astrakhan_kept" in event


def check_golden_horde_resolution() -> None:
    event = event_block("rip_volga_history.2")
    trigger = named_block(event, "trigger")
    assert "tag = GOL" in trigger and "is_year = 1502" in trigger
    assert "NOT = { is_year = 1503 }" in trigger and "exists = CRI" in trigger
    options = [
        event[m.start() : matching_brace(event, event.index("{", m.start())) + 1]
        for m in re.finditer(r"(?m)^\toption\s*=\s*\{", event)
    ]
    assert len(options) == 2
    collapse, survive = options
    assert "factor = 100" in collapse and "NOT = { num_of_cities = 6 }" in collapse
    assert "288 = { add_core = AST }" in collapse
    assert "cede_province = AST" in collapse and "release = AST" in collapse
    assert "CRI = { inherit = ROOT }" in collapse
    assert "factor = 100" in survive and "num_of_cities = 6" in survive


def check_russian_conquest() -> None:
    event = event_block("rip_volga_history.3")
    trigger = named_block(event, "trigger")
    assert "tag = RUS" in trigger and "is_year = 1556" in trigger
    assert "exists = AST" in trigger and "owns = 464" in trigger
    assert "NOT = { is_at_war = yes }" in trigger
    assert "AST = { inherit = ROOT }" in event


def check_localisation() -> None:
    keys = {
        "rip_volga_history.1.t",
        "rip_volga_history.1.d",
        "rip_volga_history.1.a",
        "rip_volga_history.1.b",
        "rip_volga_history.2.t",
        "rip_volga_history.2.d",
        "rip_volga_history.2.a",
        "rip_volga_history.2.b",
        "rip_volga_history.3.t",
        "rip_volga_history.3.d",
        "rip_volga_history.3.a",
        "rip_volga_history.3.b",
    }
    for language in ("english", "french", "german", "spanish"):
        text = read(f"localisation/RIP_shared_volga_history_l_{language}.yml")
        found = set(re.findall(r"(?m)^\s*([a-z0-9_.]+):0", text))
        assert keys <= found, f"{language}: missing {sorted(keys - found)}"


def main() -> int:
    try:
        check_astrakhan_restoration()
        check_golden_horde_resolution()
        check_russian_conquest()
        check_localisation()
    except (AssertionError, KeyError, ValueError) as error:
        print(f"Volga history event contract failed: {error!r}")
        return 1
    print("VOLGA HISTORY EVENTS PASS: Astrakhan restoration, weak-Horde crisis, 1556 Russian annexation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
