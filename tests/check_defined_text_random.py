"""Verify every multi-branch defined_text block declares random = no and descending rank ladders.

Run from mod root: ``python -B tests/check_defined_text_random.py``.
"""
from __future__ import annotations

import re
import sys

from clausewitz_testlib import ROOT, keyed_blocks


def check_text(filename: str, text: str) -> list[str]:
    """Return failures for defined_text blocks missing random = no or ascending rank ladders."""
    errors: list[str] = []
    clean = re.sub(r"#[^\n]*", "", text)
    for _, block in keyed_blocks(clean, "defined_text"):
        m = re.search(r"\bname\s*=\s*([A-Za-z0-9_.\-]+)", block)
        name = m.group(1) if m else "<unnamed>"
        branches = [b for _, b in keyed_blocks(block, "text")]
        if len(branches) > 1 and not re.search(r"\brandom\s*=\s*no\b", block):
            errors.append(f"{filename} :: {name}: missing random = no across {len(branches)} branches")
        # Check rank ordering: within blocks using government_rank triggers, rank 1 must not precede rank 2/3
        # for identical flag sets (EU4 evaluates government_rank = N as >= N).
        seen_ranks_by_context: dict[str, list[int]] = {}
        for branch in branches:
            rm = re.search(r"\bgovernment_rank\s*=\s*(\d+)", branch)
            if not rm:
                continue
            rank = int(rm.group(1))
            ctx = re.sub(r"\bgovernment_rank\s*=\s*\d+", "", branch)
            ctx = re.sub(r"\blocalisation_key\s*=\s*\S+", "", ctx)
            ctx = re.sub(r"\s+", " ", ctx).strip()
            prev = seen_ranks_by_context.setdefault(ctx, [])
            if any(p < rank for p in prev):
                errors.append(f"{filename} :: {name}: government_rank = {rank} follows lower rank {prev}")
            prev.append(rank)
    return errors


def run_self_tests() -> None:
    """Verify planted overlapping ladders and ascending rank orders are caught."""
    planted_ladder = """
    defined_text = {
        name = GetPlantedVar
        text = { trigger = { check_variable = { which = foo value = 10 } } localisation_key = K10 }
        text = { trigger = { always = yes } localisation_key = K0 }
    }
    """
    assert check_text("planted.txt", planted_ladder), "Failed to catch missing random = no on check_variable ladder"

    planted_always = """
    defined_text = {
        name = GetPlantedAlways
        text = { trigger = { tag = KIE } localisation_key = KIE }
        text = { trigger = { always = yes } localisation_key = OTHER }
    }
    """
    assert check_text("planted.txt", planted_always), "Failed to catch missing random = no with always = yes fallback"

    planted_rank = """
    defined_text = {
        name = GetPlantedRank
        random = no
        text = { trigger = { government_rank = 1 } localisation_key = R1 }
        text = { trigger = { government_rank = 2 } localisation_key = R2 }
    }
    """
    assert check_text("planted.txt", planted_rank), "Failed to catch ascending government_rank order"


def main() -> int:
    run_self_tests()
    errors: list[str] = []
    checked = 0
    for path in sorted((ROOT / "customizable_localization").glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig")
        checked += len(list(keyed_blocks(re.sub(r"#[^\n]*", "", text), "defined_text")))
        errors.extend(check_text(path.name, text))

    if errors:
        print("DEFINED_TEXT RANDOM=NO FAIL:")
        for item in errors:
            print("  -", item)
        return 1

    print(f"DEFINED_TEXT RANDOM=NO PASS: {checked} defined_text blocks verified (3 planted violations caught)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
