"""Check that RIP event modifier bonuses do not exceed vanilla EU4 1.37.5 limits.

Run from mod root: ``python -B tests/check_event_modifier_scale.py``.

Modeled on ``check_idea_scale.py``: for every numeric modifier key shared with
vanilla ``common/event_modifiers/*.txt``, bonuses (positive for beneficial keys,
negative for keys in ``NEGATIVE_IS_BONUS``) cannot exceed the extreme value in
vanilla event modifiers. Intentional crisis/disaster penalties in the opposite
sign are allowed. Skips cleanly when an unpacked EU4 install is unavailable.
"""
from __future__ import annotations

import io
import re
import sys
from pathlib import Path

from clausewitz_testlib import ROOT, vanilla_root

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

METADATA_KEYS = {"picture", "religion", "is_trade_goods_size_modifier"}

# Keys where a negative numeric value is a player-facing benefit.
NEGATIVE_IS_BONUS = {
    "adm_tech_cost_modifier",
    "advisor_cost",
    "ae_impact",
    "all_power_cost",
    "army_tradition_decay",
    "artillery_cost",
    "autonomy_change_time",
    "build_cost",
    "build_time",
    "cavalry_cost",
    "construction_time",
    "core_creation",
    "culture_conversion_cost",
    "development_cost",
    "dip_tech_cost_modifier",
    "diplomatic_annexation_cost",
    "embracement_cost",
    "envoy_travel_time",
    "fire_damage_received",
    "fort_maintenance_modifier",
    "global_autonomy",
    "global_monthly_devastation",
    "global_regiment_cost",
    "global_regiment_recruit_speed",
    "global_ship_cost",
    "global_ship_recruit_speed",
    "global_unrest",
    "harsh_treatment_cost",
    "idea_cost",
    "infantry_cost",
    "interest",
    "land_attrition",
    "land_maintenance_modifier",
    "liberty_desire",
    "liberty_desire_from_subject_development",
    "local_autonomy",
    "local_build_cost",
    "local_build_time",
    "local_construction_time",
    "local_core_creation",
    "local_culture_conversion_cost",
    "local_development_cost",
    "local_fort_maintenance_modifier",
    "local_governing_cost",
    "local_regiment_cost",
    "local_ship_cost",
    "local_state_maintenance_modifier",
    "local_unrest",
    "local_years_of_nationalism",
    "merc_maintenance_modifier",
    "mercantilism_cost",
    "mercenary_cost",
    "mil_tech_cost_modifier",
    "min_autonomy",
    "missionary_maintenance_cost",
    "morale_damage_received",
    "naval_maintenance_modifier",
    "navy_tradition_decay",
    "prestige_decay",
    "promote_culture_cost",
    "province_warscore_cost",
    "reduce_inflation_cost",
    "regiment_cost",
    "reinforce_cost_modifier",
    "same_culture_advisor_cost",
    "ship_recruit_speed",
    "shock_damage_received",
    "stability_cost_modifier",
    "state_governing_cost",
    "state_maintenance_modifier",
    "technology_cost",
    "unjustified_demands",
    "war_exhaustion",
    "war_exhaustion_cost",
    "war_taxes_cost_modifier",
    "yearly_corruption",
    "years_of_nationalism",
}


def parse_modifier_blocks(text: str) -> dict[str, str]:
    """Return {modifier_name: body_text} for top-level blocks in an event_modifiers file."""
    clean = re.sub(r"#[^\n]*", "", text)
    out: dict[str, str] = {}
    depth = 0
    name: str | None = None
    buf: list[str] = []
    for line in clean.splitlines():
        if depth == 0:
            m = re.match(r"^\s*([A-Za-z0-9_.\-]+)\s*=\s*\{", line)
            if m:
                name = m.group(1)
                buf = [line[m.end():]]
                depth = line.count("{") - line.count("}")
                if depth <= 0:
                    out[name] = "\n".join(buf)
                    name = None
                    depth = 0
        else:
            buf.append(line)
            depth += line.count("{") - line.count("}")
            if depth <= 0:
                assert name is not None
                out[name] = "\n".join(buf)
                name = None
                depth = 0
    return out


def load_modifiers(folder: Path) -> dict[str, tuple[str, dict[str, float]]]:
    """Load {modifier_name: (filename, {key: float_value})} from a folder."""
    loaded: dict[str, tuple[str, dict[str, float]]] = {}
    for path in sorted(folder.glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for name, body in parse_modifier_blocks(text).items():
            values: dict[str, float] = {}
            for key, raw_val in re.findall(r"\b([a-z][a-z0-9_]*)\s*=\s*(-?\d+(?:\.\d+)?)", body):
                if key not in METADATA_KEYS:
                    values[key] = float(raw_val)
            loaded[name] = (path.name, values)
    return loaded


def check_entries(
    entries: dict[str, tuple[str, dict[str, float]]],
    vmax: dict[str, float],
    vmin: dict[str, float],
    skip_names: set[str] | frozenset[str] = frozenset(),
) -> list[str]:
    """Return failure strings for any bonus exceeding vanilla event-modifier bounds."""
    errors: list[str] = []
    for name, (fname, values) in sorted(entries.items()):
        if name in skip_names:
            continue
        for key, value in sorted(values.items()):
            if value > 0 and key not in NEGATIVE_IS_BONUS and key in vmax and value > vmax[key] + 1e-9:
                errors.append(f"{fname} :: {name}: {key} = {value:g} > vanilla max {vmax[key]:g}")
            elif value < 0 and key in NEGATIVE_IS_BONUS and key in vmin and value < vmin[key] - 1e-9:
                errors.append(f"{fname} :: {name}: {key} = {value:g} < vanilla min {vmin[key]:g}")
    return errors


def run_self_tests(vmax: dict[str, float], vmin: dict[str, float]) -> None:
    """Verify planted over-scaled bonuses fail while harsh crisis penalties pass."""
    planted_bad = {
        "planted_pos": ("planted.txt", {"land_forcelimit_modifier": 0.5}),
        "planted_neg": ("planted.txt", {"global_autonomy": -1.0}),
    }
    bad_errors = check_entries(planted_bad, vmax, vmin)
    assert len(bad_errors) == 2, f"Expected 2 planted bonus failures, got: {bad_errors}"

    planted_penalties = {
        "planted_crisis": ("planted.txt", {"liberty_desire": 100.0, "prestige": -5.0, "global_autonomy": 0.25}),
    }
    penalty_errors = check_entries(planted_penalties, vmax, vmin)
    assert not penalty_errors, f"Planted penalties should be allowed: {penalty_errors}"


def check_event_modifiers(game: Path) -> tuple[list[str], int]:
    """Validate mod event modifiers against vanilla EU4 1.37.5 bonus bounds."""
    vmods = load_modifiers(game / "common/event_modifiers")
    vmax: dict[str, float] = {}
    vmin: dict[str, float] = {}
    for _, values in vmods.values():
        for key, value in values.items():
            if value > 0:
                vmax[key] = max(vmax.get(key, 0.0), value)
            elif value < 0:
                vmin[key] = min(vmin.get(key, 0.0), value)

    run_self_tests(vmax, vmin)

    mmods = load_modifiers(ROOT / "common/event_modifiers")
    errors = check_entries(mmods, vmax, vmin, skip_names=set(vmods))
    mod_only = len(set(mmods) - set(vmods))
    return errors, mod_only


def main() -> int:
    game = vanilla_root()
    if game is None:
        print("EVENT MODIFIER SCALE SKIPPED: installed EU4 1.37 not found")
        return 0

    errors, mod_only = check_event_modifiers(game)
    if errors:
        print("EVENT MODIFIER SCALE FAIL:")
        for item in errors:
            print("  -", item)
        return 1

    print(f"EVENT MODIFIER SCALE PASS: {mod_only} mod event modifiers within vanilla 1.37.5 bonus bounds (2 planted violations caught)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
