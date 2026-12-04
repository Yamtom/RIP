"""Verify that live event link auditing runs independently of the historical migration snapshot."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile

from clausewitz_testlib import ROOT
from check_event_reachability import SAVE_COMPATIBILITY

sys.path.insert(0, str(ROOT / "tools"))
import audit_event_links  # noqa: E402


def main() -> None:
    # 1. Compatibility exports required by tools/migrate_event_files.py.
    for attr in ("inventory", "read", "vanilla_root", "validate_migration_baseline", "audit_live"):
        assert hasattr(audit_event_links, attr), f"Missing export {attr} in tools/audit_event_links.py"

    # 2. Historical 881-ID migration snapshot remains valid on its own terms.
    baseline_path = ROOT / "tools/data/event_layout_manifest.json"
    baseline = audit_event_links.validate_migration_baseline(baseline_path)
    assert len(baseline["events"]) == 881, len(baseline["events"])

    # 3. Live audit succeeds independently against current tree.
    result = audit_event_links.audit_live(ROOT, baseline_path=baseline_path)
    assert result["event_count"] >= 939, result["event_count"]
    assert set(result["unreachable_ids"]) == SAVE_COMPATIBILITY, (
        result["unreachable_ids"], sorted(SAVE_COMPATIBILITY)
    )
    assert result["archived_event_calls"] == []
    assert result["event_kind_mismatches"] == []
    if result["vanilla"] is not None:
        assert result["missing_direct_event_calls"] == []
        assert result["unresolved_repository_event_calls"] == []
    hist = result["historical_migration_baseline"]
    assert hist is not None and hist["baseline_event_count"] == 881

    # 4. CLI execution writes JSON output without touching historical docs.
    historical_doc = ROOT / "docs/EVENTS_LAYOUT_AUDIT_20261027.uk.md"
    before_bytes = historical_doc.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        out_json = Path(tmp) / "events_links.json"
        res = subprocess.run(
            [sys.executable, "-B", str(ROOT / "tools/audit_event_links.py"), "--output", str(out_json)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        assert res.returncode == 0, f"audit_event_links.py failed:\n{res.stdout}\n{res.stderr}"
        written = json.loads(out_json.read_text(encoding="utf-8"))
        assert written["event_count"] == result["event_count"]
        assert written["historical_migration_baseline"]["baseline_event_count"] == 881
    assert historical_doc.read_bytes() == before_bytes, "Historical audit doc must not be overwritten"

    print(f"EVENT LINK AUDIT TEST PASS: {result['event_count']} live events audited; "
          f"881-ID historical migration baseline preserved untouched.")


if __name__ == "__main__":
    main()
