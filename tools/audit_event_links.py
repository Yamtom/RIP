"""Reproducible static event dependency inventory; does not simulate EU4 scopes."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

from event_layout import ROOT, event_id, format_script, statements, tokens

sys.path.insert(0, str(ROOT / "tests"))
from clausewitz_testlib import keyed_blocks, vanilla_root, vanilla_version  # noqa: E402

EVENT_TYPES = ("country_event", "province_event", "unit_event")
SCRIPT_ROOTS = (
    "common",
    "decisions",
    "missions",
    "history",
    "interface",
    "customizable_localization",
)
BASELINE_PATH = ROOT / "tools/data/event_layout_manifest.json"
ARCHIVE_DIR = ROOT / "tests/dev_tools/archived_events"
DEFAULT_OUTPUT = ROOT / "outputs/events_links.json"


def read(path: Path) -> str:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def digest(body: str) -> str:
    return hashlib.sha256(json.dumps(tokens(body), ensure_ascii=False).encode("utf-8")).hexdigest()


def inventory(root: Path) -> dict[str, dict]:
    result: dict[str, dict] = {}
    events_dir = root / "events"
    if not events_dir.is_dir():
        return result
    for path in sorted(events_dir.glob("*.txt")):
        for kind, body in statements(read(path)):
            if kind in EVENT_TYPES:
                eid = event_id(body)
                assert eid not in result, f"Duplicate {eid}: {path}"
                result[eid] = {
                    "file": path.relative_to(root).as_posix(),
                    "kind": kind,
                    "sha256_tokens": digest(body),
                    "body": body,
                }
    return result


def validate_migration_baseline(baseline_path: Path = BASELINE_PATH) -> dict:
    """Validate the historical 2026-10-27 event layout migration manifest."""
    assert baseline_path.is_file(), f"Missing migration baseline: {baseline_path}"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    assert isinstance(baseline.get("events"), dict) and baseline["events"], "Baseline events missing"
    assert isinstance(baseline.get("files"), dict) and baseline["files"], "Baseline files map missing"
    assert isinstance(baseline.get("vanilla_filename_overrides"), list), "Baseline overrides missing"
    for eid, entry in baseline["events"].items():
        assert isinstance(entry.get("file"), str) and entry["file"].startswith("events/"), (eid, entry)
        assert entry.get("kind") in EVENT_TYPES, (eid, entry)
        sha = entry.get("sha256_tokens", "")
        assert re.fullmatch(r"[0-9a-f]{64}", sha), (eid, sha)
    return baseline


def _archived_inventory(root: Path) -> set[str]:
    archive = root / "tests/dev_tools/archived_events"
    if not archive.is_dir():
        return set()
    archived: set[str] = set()
    for path in sorted(archive.glob("*.txt")):
        for kind, body in statements(read(path)):
            if kind in EVENT_TYPES:
                eid = event_id(body)
                assert eid not in archived, f"Duplicate archived event {eid}: {path}"
                archived.add(eid)
    return archived


def audit_live(
    root: Path = ROOT,
    baseline_path: Path | None = BASELINE_PATH,
    require_vanilla: bool = False,
    strict_migration_match: bool = False,
) -> dict:
    """Audit live event links independently from the historical migration snapshot."""
    baseline = None
    if baseline_path is not None and (strict_migration_match or baseline_path.is_file()):
        baseline = validate_migration_baseline(baseline_path)

    events = inventory(root)
    style_drift_files: list[str] = []
    for path in sorted((root / "events").glob("*.txt")):
        raw = path.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), path
        text = raw.decode("utf-8")
        if text.replace("\r\n", "\n") != format_script(text):
            style_drift_files.append(path.relative_to(root).as_posix())
        namespaces = {tokens(b)[2] for k, b in statements(text) if k == "namespace"}
        for k, b in statements(text):
            if k in EVENT_TYPES:
                eid = event_id(b)
                assert "." not in eid or eid.split(".")[0] in namespaces, (path, eid)

    archived_ids = _archived_inventory(root)
    overlap = sorted(archived_ids & set(events))
    assert not overlap, f"Archived event IDs still live: {overlap}"

    vanilla = vanilla_root()
    if require_vanilla:
        assert vanilla is not None, "Install supported vanilla EU4 to resolve inherited references"
    vanilla_events = inventory(vanilla) if vanilla is not None else {}
    overrides = (
        sorted(p.name for p in (root / "events").glob("*.txt") if (vanilla / "events" / p.name).exists())
        if vanilla is not None
        else []
    )
    effective_ids = set(events) | {
        eid for eid, item in vanilla_events.items() if Path(item["file"]).name not in overrides
    }

    if strict_migration_match:
        assert baseline is not None, "Migration baseline is required for --strict-migration-match"
        assert set(events) == set(baseline["events"]), "Event ID set changed relative to migration baseline"
        for eid, entry in events.items():
            assert entry["sha256_tokens"] == baseline["events"][eid]["sha256_tokens"], (
                f"Event tokens changed: {eid}"
            )
        assert not style_drift_files, f"Style drift: {style_drift_files}"
        assert overrides == baseline["vanilla_filename_overrides"], "Vanilla filename override changed"

    uses: dict[str, list[str]] = defaultdict(list)
    symbols: dict[str, set[str]] = defaultdict(set)
    state_by_event: dict[str, list[str]] = {}
    event_tokens_map: dict[str, set[str]] = {}
    for eid, entry in events.items():
        tok_list = tokens(entry["body"])
        event_tokens_map[eid] = {t.strip('"') for t in tok_list}
        code = " ".join(tok_list)
        names = re.findall(
            r'\b(?:set_country_flag|clr_country_flag|has_country_flag|set_province_flag|'
            r'clr_province_flag|has_province_flag|has_global_flag|set_global_flag|'
            r'clr_global_flag|has_saved_event_target|save_event_target_as|'
            r'save_global_event_target_as|which|flag)\s*=\s*([^\s{}]+)',
            code,
        )
        state_by_event[eid] = sorted({n.strip('"') for n in names})

    state_names = {n for names in state_by_event.values() for n in names}
    state_uses: dict[str, list[str]] = defaultdict(list)
    call_kinds: list[dict] = []
    unresolved_repository_calls: list[dict] = []
    parameterized_repository_calls: list[dict] = []
    archived_event_calls: list[dict] = []
    reachable = {
        eid
        for eid, entry in events.items()
        if not re.search(r"\bis_triggered_only\s*=\s*yes\b", entry["body"])
    }
    live_ids = set(events)

    for directory in ("events", *SCRIPT_ROOTS):
        dir_path = root / directory
        if not dir_path.is_dir():
            continue
        for path in sorted(dir_path.rglob("*")):
            if not path.is_file() or path.suffix not in (".txt", ".gui", ".gfx"):
                continue
            text = read(path)
            rel = path.relative_to(root).as_posix()
            for line_no, line in enumerate(text.splitlines(), 1):
                line_tokens = {t.strip('"') for t in tokens(line)}
                for token in sorted(line_tokens):
                    if token in events:
                        uses[token].append(f"{rel}:{line_no}")
                    if token in state_names:
                        state_uses[token].append(f"{rel}:{line_no}")
                    if token in archived_ids:
                        archived_event_calls.append({"file": rel, "line": line_no, "id": token})
                if directory != "events":
                    reachable.update(line_tokens & live_ids)
            for kind in EVENT_TYPES:
                for offset, body in keyed_blocks(text, kind):
                    try:
                        target = event_id(body)
                    except ValueError:
                        continue
                    line_no = text.count("\n", 0, offset) + 1
                    if target.startswith("$") and target.endswith("$"):
                        parameterized_repository_calls.append(
                            {"file": rel, "line": line_no, "parameter": target}
                        )
                    elif vanilla is not None and target not in effective_ids:
                        unresolved_repository_calls.append(
                            {"file": rel, "line": line_no, "id": target}
                        )
                    if target in events and events[target]["kind"] != kind:
                        call_kinds.append(
                            {
                                "file": rel,
                                "line": line_no,
                                "id": target,
                                "call": kind,
                                "definition": events[target]["kind"],
                            }
                        )
            if directory == "common":
                for m in re.finditer(r"(?m)^([\w.:-]+)\s*=\s*\{", text):
                    symbols[m[1]].add(rel)

    pending = list(reachable)
    while pending:
        curr = pending.pop()
        next_events = (event_tokens_map[curr] & live_ids) - reachable
        reachable.update(next_events)
        pending.extend(next_events)
    unreachable_ids = sorted(live_ids - reachable)

    loc: dict[str, set[str]] = defaultdict(set)
    loc_roots = ([vanilla] if vanilla is not None else []) + [root]
    for loc_root in loc_roots:
        loc_dir = loc_root / "localisation"
        if not loc_dir.is_dir():
            continue
        for path in sorted(loc_dir.rglob("*l_english.yml")):
            for m in re.finditer(r'^\s*([\w.:-]+):\d*\s*"', read(path), re.M):
                prefix = "mod/" if loc_root == root else "vanilla/"
                loc[m[1]].add(prefix + path.relative_to(loc_root).as_posix())

    rows: dict[str, dict] = {}
    missing_calls: list[tuple[str, str]] = []
    isolated: list[str] = []
    for eid, entry in events.items():
        body = entry["body"]
        code = tokens(body)
        calls = []
        for kind in EVENT_TYPES:
            for _, nested in keyed_blocks(" ".join(code[3:-1]), kind):
                calls.append(event_id(nested))
        if vanilla is not None:
            missing_calls.extend((eid, target) for target in calls if target not in effective_ids)
        dependencies = {
            s: sorted(symbols[s]) for s in sorted({t.strip('"') for t in code}) if s in symbols
        }
        loc_keys = sorted({t.strip('"') for t in code if t.strip('"') in loc})
        triggered = bool(re.search(r"\bis_triggered_only\s*=\s*yes\b", body))
        if triggered and len(uses[eid]) <= 1:
            isolated.append(eid)
        rows[eid] = {
            "file": entry["file"],
            "kind": entry["kind"],
            "sha256_tokens": entry["sha256_tokens"],
            "source_file_before": baseline["events"].get(eid, {}).get("file") if baseline else None,
            "uses_including_definition": uses[eid],
            "calls": calls,
            "resolved_mod_symbols": dependencies,
            "state_symbol_uses": {k: state_uses[k] for k in state_by_event[eid]},
            "localisation": {k: sorted(loc[k]) for k in loc_keys},
            "triggered_only": triggered,
            "vanilla_same_id": vanilla_events.get(eid, {}).get("file"),
        }

    assert not archived_event_calls, f"Live callers reference archived events: {archived_event_calls}"
    assert not call_kinds, f"Event kind mismatches: {call_kinds}"
    if vanilla is not None:
        assert not missing_calls, f"Missing direct event calls: {missing_calls}"
        assert not unresolved_repository_calls, (
            f"Unresolved repository event calls: {unresolved_repository_calls}"
        )

    baseline_summary = None
    if baseline is not None:
        base_events = baseline["events"]
        added = sorted(set(events) - set(base_events))
        removed = sorted(set(base_events) - set(events))
        common_ids = set(events) & set(base_events)
        changed = sorted(
            eid
            for eid in common_ids
            if events[eid]["sha256_tokens"] != base_events[eid]["sha256_tokens"]
        )
        baseline_summary = {
            "manifest_path": baseline_path.relative_to(root).as_posix()
            if baseline_path and baseline_path.is_relative_to(root)
            else str(baseline_path),
            "baseline_event_count": len(base_events),
            "added_since_baseline": added,
            "removed_since_baseline": removed,
            "changed_tokens_since_baseline": changed,
            "unchanged_since_baseline_count": len(common_ids) - len(changed),
            "baseline_vanilla_filename_overrides": baseline["vanilla_filename_overrides"],
        }

    return {
        "vanilla": str(vanilla) if vanilla is not None else None,
        "version": vanilla_version(vanilla) if vanilla is not None else None,
        "scope": "Exact-token source links; no scope simulation or runtime proof. Dynamic/generated references need review.",
        "files_before": len(baseline["files"]) if baseline else None,
        "files_after": len(list((root / "events").glob("*.txt"))),
        "event_count": len(events),
        "source_reachable_count": len(reachable),
        "unreachable_ids": unreachable_ids,
        "archived_event_count": len(archived_ids),
        "vanilla_event_count": len(vanilla_events) if vanilla is not None else None,
        "vanilla_filename_overrides": overrides,
        "style_drift_files": style_drift_files,
        "missing_direct_event_calls": missing_calls,
        "event_kind_mismatches": call_kinds,
        "unresolved_repository_event_calls": unresolved_repository_calls,
        "parameterized_repository_event_calls": parameterized_repository_calls,
        "archived_event_calls": archived_event_calls,
        "triggered_without_other_literal_use_review": isolated,
        "historical_migration_baseline": baseline_summary,
        "events": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Live static event link audit for RIP.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Output JSON path (default: outputs/events_links.json)")
    parser.add_argument("--check", action="store_true",
                        help="Validate live event links and historical baseline without writing files")
    parser.add_argument("--check-migration-baseline", action="store_true",
                        help="Only validate tools/data/event_layout_manifest.json and exit")
    parser.add_argument("--strict-migration-match", action="store_true",
                        help="Require live events to match the 2026-10-27 migration baseline exactly")
    parser.add_argument("--require-vanilla", action="store_true",
                        help="Fail if local EU4 vanilla installation is not found")
    args = parser.parse_args()

    if args.check_migration_baseline:
        baseline = validate_migration_baseline(BASELINE_PATH)
        print(f"MIGRATION BASELINE PASS: {len(baseline['events'])} historical event IDs validated in {BASELINE_PATH.name}.")
        return

    out = audit_live(
        ROOT,
        baseline_path=BASELINE_PATH,
        require_vanilla=args.require_vanilla,
        strict_migration_match=args.strict_migration_match,
    )
    if not args.check:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    base = out["historical_migration_baseline"]
    base_note = (
        f"historical baseline {base['baseline_event_count']} IDs "
        f"(+{len(base['added_since_baseline'])}/-{len(base['removed_since_baseline'])}/"
        f"~{len(base['changed_tokens_since_baseline'])})"
        if base
        else "no baseline"
    )
    print(
        f"LIVE EVENT AUDIT PASS: {out['event_count']} live events across {out['files_after']} files; "
        f"{out['source_reachable_count']} source-reachable, {len(out['unreachable_ids'])} isolated/compat, "
        f"{out['archived_event_count']} archived; {base_note}."
    )
    if not args.check:
        print(args.output)


if __name__ == "__main__":
    main()
