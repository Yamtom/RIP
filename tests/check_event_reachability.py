"""Check source entry points and retired event IDs. EU4 runtime is a separate test."""
from pathlib import Path
import re
import sys

from clausewitz_testlib import ROOT

sys.path.insert(0, str(ROOT / "tools"))
from event_layout import event_id, statements, tokens

EVENT_TYPES = {"country_event", "province_event", "unit_event"}
SAVE_COMPATIBILITY = {
    "rip_ro_authority.1",  # Drains a previously queued blessing event.
    "ruthenian_factions.1",
    "ruthenian_factions.2",
}
SCRIPT_ROOTS = ("common", "decisions", "missions", "history", "interface", "customizable_localization")
ARCHIVE = ROOT / "tests/dev_tools/archived_events"


def event_bodies(directory: Path) -> dict[str, str]:
    events: dict[str, str] = {}
    for path in sorted(directory.glob("*.txt")):
        for kind, body in statements(path.read_text(encoding="utf-8-sig")):
            if kind in EVENT_TYPES:
                key = event_id(body)
                assert key not in events, (path, key)
                events[key] = " ".join(tokens(body))
    return events


def references(code: str, ids: set[str]) -> set[str]:
    return {token.strip('"') for token in tokens(code)} & ids


def main() -> None:
    live = event_bodies(ROOT / "events")
    archived = set(event_bodies(ARCHIVE))
    assert archived and archived.isdisjoint(live), sorted(archived & live.keys())
    live_ids = set(live)
    reachable = {
        key for key, body in live.items()
        if not re.search(r"\bis_triggered_only\s*=\s*yes\b", body)
    }
    for directory in ("events", *SCRIPT_ROOTS):
        for path in (ROOT / directory).rglob("*"):
            if not path.is_file() or path.suffix not in (".txt", ".gfx", ".gui"):
                continue
            code = path.read_text(encoding="utf-8-sig", errors="replace")
            dead_calls = references(code, archived)
            assert not dead_calls, (path.relative_to(ROOT), sorted(dead_calls))
            if directory != "events":
                reachable.update(references(code, live_ids))
    pending = list(reachable)
    while pending:
        next_events = references(live[pending.pop()], live_ids) - reachable
        reachable.update(next_events)
        pending.extend(next_events)
    unreachable = live_ids - reachable
    assert unreachable == SAVE_COMPATIBILITY, sorted(unreachable ^ SAVE_COMPATIBILITY)
    print(f"EVENT REACHABILITY PASS: {len(reachable)} source-reachable, "
          f"{len(SAVE_COMPATIBILITY)} save-compatible, {len(archived)} archived.")


if __name__ == "__main__":
    main()
