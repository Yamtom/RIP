#!/usr/bin/env python3
"""Events that make the Sich a subject and the Khmelnytsky uprising stay inside their era (static only)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from clausewitz_testlib import named_block, read  # noqa: E402


def main() -> int:
    events = read("events/RIP_ZAZ_ZaporizhiaFlavor.txt")
    for event_id, first, last in (("zaz_flavor.6", 1600, 1670), ("zaz_flavor.13", 1648, 1775)):
        start = events.index(f"id = {event_id}\n") if f"id = {event_id}\n" in events else events.index(f"id = {event_id}\r\n")
        trigger = named_block(events[start:], "trigger")
        assert re.search(rf"(?m)^\t\tis_year = {first}\s*$", trigger), (event_id, "lower bound")
        assert f"NOT = {{ is_year = {last} }}" in trigger, (event_id, "upper bound")
        assert "manpower_percentage" not in trigger, (event_id, "dateless route is back")

    disaster = named_block(read("common/disasters/shared_ruthenian_disasters.txt"), "khmelnytsky_uprising")
    potential = named_block(disaster, "potential")
    assert "is_year = 1620" in potential and "NOT = { is_year = 1660 }" in potential
    print("ZAZ SUBJECTION WINDOWS PASS: both subjection events and the uprising are bound to their era.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
