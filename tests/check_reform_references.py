"""Resolve every literal has_reform reference in missions, events, and decisions.

The mod inherits vanilla reforms, so a mod-only registry would report many
false positives. Use the supported installed EU4 lookup when available. Without
it, still validate every mod reform (including mod-only prefixes); explicitly
report vanilla-looking references that cannot be certified in this environment.
"""

from __future__ import annotations

import difflib

from check_custom_loc_reform_ids import defined_reforms, judge, references, selftest
from clausewitz_testlib import ROOT, vanilla_root


SCRIPT_DIRS = ("missions", "events", "decisions")


def main() -> int:
    # Reuse the planted parser/judgement cases so a broken matcher cannot pass
    # merely because the source scan happens not to contain its test case.
    selftest()
    mod_ids = defined_reforms(ROOT / "common/government_reforms")
    assert mod_ids, "common/government_reforms is empty: no mod reforms can be validated"

    installed = vanilla_root()
    vanilla_ids = (
        defined_reforms(installed / "common/government_reforms")
        if installed is not None
        else None
    )
    if vanilla_ids is not None:
        assert vanilla_ids, f"No vanilla reforms found in {installed / 'common/government_reforms'}"
        registry = mod_ids | vanilla_ids
    else:
        registry = mod_ids

    files = sorted(
        path
        for directory in SCRIPT_DIRS
        for path in (ROOT / directory).rglob("*.txt")
    )
    assert files, "No mission, event, or decision script files found"

    failures: list[str] = []
    unverified: dict[str, str] = {}
    checked = 0
    mod_references = 0
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for ident, line in references(text):
            checked += 1
            if ident in mod_ids:
                mod_references += 1
            verdict = judge(ident, mod_ids, vanilla_ids)
            if verdict == "missing":
                candidates = registry if vanilla_ids is not None else mod_ids
                hint = difflib.get_close_matches(ident, sorted(candidates), n=1)
                failures.append(
                    f"{relative}:{line}: has_reform = {ident} names no registered reform"
                    + (f" (did you mean {hint[0]}?)" if hint else "")
                )
            elif verdict == "unverified":
                unverified.setdefault(ident, f"{relative}:{line}")

    assert checked, "No has_reform references found: the matcher or script scan is broken"
    assert mod_references, "No references to mod reforms were checked"
    if failures:
        print(f"{len(failures)} has_reform reference(s) name no reform:")
        print("\n".join(f"  {failure}" for failure in failures))
        return 1

    if unverified:
        print(
            f"SKIP: {len(unverified)} vanilla-looking reform ID(s) cannot be verified "
            "without a compatible EU4 1.37.x install (EU4_DIR):"
        )
        for ident, location in sorted(unverified.items()):
            print(f"  {location}: has_reform = {ident}")

    vanilla_count = len(vanilla_ids) if vanilla_ids is not None else 0
    print(
        f"PASS: checked {checked} has_reform references in {len(files)} scripts; "
        f"{len(mod_ids)} mod reforms and {vanilla_count} vanilla reforms in the registry, "
        f"{mod_references} references resolve to mod reforms, {len(unverified)} unverified"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
