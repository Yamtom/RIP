"""Source-contract test for Chernihiv doctrine branch switching and save/load restoration.

Executes the live missions/Chernihiv_Missions.txt, events/RIP_CHR_Chernihiv.txt,
common/on_actions/RIP_CHR_on_actions.txt, and common/scripted_effects/chr_effects.txt
across four lifecycle stages:
  1. Before doctrine choice (placeholder slot-2 branch active, triggers locked).
  2. After Option A (Diplomatic branch swapped in, downstream flags verified).
  3. After Option B (Militarized/Frontier branch swapped in, downstream flags verified).
  4. After save/load via on_startup (persisted state and legacy save restoration).

Bounded source model only; does not launch or prove EU4 runtime UI rendering.
"""
from __future__ import annotations

import re

from church_testlib import EFFECTS, TRIGGERS, World as BaseWorld, parse
from clausewitz_testlib import read


def parse_clausewitz(text: str) -> list:
    tokens = re.findall(r'"[^"\n]*"|[{}=]|[^\s{}=]+', re.sub(r"#[^\n]*", "", text))
    pos = 0

    def block():
        nonlocal pos
        result = []
        while pos < len(tokens) and tokens[pos] != "}":
            key = tokens[pos]
            if pos + 1 < len(tokens) and tokens[pos + 1] == "=":
                pos += 2
                if tokens[pos] == "{":
                    pos += 1
                    value = block()
                    assert tokens[pos] == "}"
                    pos += 1
                else:
                    value = tokens[pos].strip('"')
                    pos += 1
                result.append((key, value))
            else:
                pos += 1
                result.append(key.strip('"'))
        return result

    return block()


TRIGGERS.update(parse(read("common/scripted_triggers/chr_chr_path_triggers.txt")))
EFFECTS.update(parse(read("common/scripted_effects/chr_effects.txt")))

CHR_MISSIONS_TEXT = read("missions/Chernihiv_Missions.txt")
CHR_MISSIONS_PARSED = parse_clausewitz(CHR_MISSIONS_TEXT)
CHR_EVENTS_PARSED = parse_clausewitz(read("events/RIP_CHR_Chernihiv.txt"))
CHR_ON_ACTIONS_PARSED = parse_clausewitz(read("common/on_actions/RIP_CHR_on_actions.txt"))

BRANCH_SERIES = (
    "chr_missions_2_branch_placeholder",
    "chr_missions_2_diplomatic",
    "chr_missions_2_frontier",
)
ALL_SLOT2_SERIES = ("chr_missions_2",) + BRANCH_SERIES
IGNORED_HELPER_EFFECTS = {
    "sloboda_ukraine_area",
    "lower_don_area",
    "1945",
    "4244",
    "chr_left_bank_monastery_investment",
    "chr_refresh_grain_directorate_effect",
    "chr_reconcile_path_province_modifiers_effect",
}
SCALAR_STATS = {
    "add_prestige": "prestige",
    "add_mil_power": "mil_power",
    "add_dip_power": "dip_power",
    "add_adm_power": "adm_power",
    "add_army_tradition": "army_tradition",
    "add_army_professionalism": "army_professionalism",
}


def _find_event(event_id: str) -> list:
    for key, value in CHR_EVENTS_PARSED:
        if key == "country_event" and isinstance(value, list):
            fields = dict(value)
            if fields.get("id") == event_id and "title" in fields:
                return value
    raise AssertionError(f"Missing country_event {event_id}")


def _event_options(event_items: list) -> list[list]:
    return [value for key, value in event_items if key == "option"]


def _series_potentials() -> dict[str, list]:
    result: dict[str, list] = {}
    for sname, sbody in CHR_MISSIONS_PARSED:
        if sname in BRANCH_SERIES:
            result[sname] = dict(sbody)["potential"]
    assert set(result) == set(BRANCH_SERIES), set(result)
    return result


def _series_missions(series_name: str) -> list[tuple[str, str, list]]:
    sbody = dict(kv for kv in CHR_MISSIONS_PARSED if isinstance(kv, tuple))[series_name]
    missions: list[tuple[str, str, list]] = []
    skip_keys = {"slot", "generic", "ai", "potential", "has_country_shield"}
    for entry in sbody:
        if isinstance(entry, tuple):
            key, value = entry
            if key not in skip_keys and isinstance(value, list):
                fields = dict(kv for kv in value if isinstance(kv, tuple))
                missions.append((key, fields.get("icon", ""), value))
    return missions


SERIES_POTENTIALS = _series_potentials()


class ChrBranchWorld(BaseWorld):
    """Bounded source interpreter for Chernihiv branch switching and on_startup."""

    def __init__(self) -> None:
        super().__init__()
        self.swaps: list[list[str]] = []

    def country(self, tag: str = "CHR", religion: str = "orthodox") -> dict:
        c = super().country(tag, religion)
        c["completed_missions"] = set()
        c["army_tradition"] = 0.0
        c["army_professionalism"] = 0.0
        return c

    def active_slot2_branches(self, scope: dict) -> list[str]:
        return [
            sname
            for sname in BRANCH_SERIES
            if self.gate(SERIES_POTENTIALS[sname], scope)
        ]

    def condition(self, key, value, scope, root, prev):
        if key == "mission_completed":
            return value in scope.get("completed_missions", set())
        return super().condition(key, value, scope, root, prev)

    def execute(self, items, scope, root=None, prev=None):
        root = root or scope
        i = 0
        while i < len(items):
            key, value = items[i]
            i += 1
            if key == "if":
                group = [(key, value)]
                while i < len(items) and items[i][0] in ("else_if", "else"):
                    group.append(items[i])
                    i += 1
                super().execute(group, scope, root, prev)
            elif key == "swap_non_generic_missions":
                assert value == "yes"
                self.swaps.append(self.active_slot2_branches(scope))
            elif key == "country_event":
                fields = dict(value)
                self.events.append((scope["id"], fields["id"]))
            elif key in SCALAR_STATS:
                stat = SCALAR_STATS[key]
                scope[stat] = scope.get(stat, 0.0) + float(value)
            elif key in IGNORED_HELPER_EFFECTS:
                continue
            else:
                super().execute([(key, value)], scope, root, prev)

    def complete_mission(self, series_name: str, mission_name: str, scope: dict) -> None:
        missions = dict((m, body) for m, _, body in _series_missions(series_name))
        body = missions[mission_name]
        scope["completed_missions"].add(mission_name)
        effect = dict(body)["effect"]
        self.execute(effect, scope)

    def run_on_startup(self, scope: dict) -> None:
        on_startup = dict(CHR_ON_ACTIONS_PARSED)["on_startup"]
        self.execute(on_startup, scope)


def test_before_choice() -> None:
    w = ChrBranchWorld()
    chr_c = w.country("CHR")

    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_branch_placeholder"]
    placeholders = _series_missions("chr_missions_2_branch_placeholder")
    assert [m for m, _, _ in placeholders] == [
        "chr_identity_branching_1",
        "chr_identity_branching_2",
        "chr_identity_branching_3",
        "chr_identity_branching_4",
    ]
    for mname, icon, body in placeholders:
        assert icon != "mission_unknown_mission", mname
        trig = dict(body)["trigger"]
        assert not w.gate(trig, chr_c), f"Placeholder {mname} must remain locked before choice"

    ev38 = _find_event("chr_flavor.38")
    ev38_trig = dict(ev38)["trigger"]
    assert not w.gate(ev38_trig, chr_c), "chr_flavor.38 must not trigger before chr_border_compacts"

    w.complete_mission("chr_missions_2", "chr_border_compacts", chr_c)
    assert "chr_border_compacts_fired" in chr_c["flags"]
    assert w.gate(ev38_trig, chr_c)
    assert w.events == [("CHR", "chr_flavor.38")]
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_branch_placeholder"]


def test_after_option_a_diplomatic() -> None:
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    w.complete_mission("chr_missions_2", "chr_border_compacts", chr_c)
    w.events.clear()

    ev38 = _find_event("chr_flavor.38")
    opt_a, _ = _event_options(ev38)
    assert dict(opt_a)["name"] == "chr_flavor.38.a"
    w.execute([k_v for k_v in opt_a if k_v[0] != "name"], chr_c)

    assert "chr_border_compacts_diplomatic_path" in chr_c["flags"]
    assert "chr_border_compacts_militarized_path" not in chr_c["flags"]
    assert "chr_border_doctrine_confirmed" in chr_c["flags"]
    assert w.swaps == [["chr_missions_2_diplomatic"]]
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_diplomatic"]
    assert w.events == [("CHR", "chr_flavor.10")]

    # Downstream diplomatic branch progression and chr_flavor.37 alignment.
    w.complete_mission("chr_missions_2_diplomatic", "chr_diplomatic_network", chr_c)
    assert "chr_border_branch_selected" in chr_c["flags"]
    assert "chr_diplomatic_branch_taken" in chr_c["flags"]
    assert "chr_frontier_branch_taken" not in chr_c["flags"]

    w.complete_mission("chr_missions_2_diplomatic", "chr_commonwealth_protectorate_mission", chr_c)
    assert "chr_polish_path_stage1" in chr_c["flags"]

    ev37 = _find_event("chr_flavor.37")
    ev37_opts = _event_options(ev37)
    allowed_37 = [dict(o)["name"] for o in ev37_opts if w.gate(dict(o)["trigger"], chr_c)]
    assert allowed_37 == ["chr_flavor.37.a"], allowed_37


def test_after_option_b_frontier() -> None:
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    w.complete_mission("chr_missions_2", "chr_border_compacts", chr_c)
    w.events.clear()

    ev38 = _find_event("chr_flavor.38")
    _, opt_b = _event_options(ev38)
    assert dict(opt_b)["name"] == "chr_flavor.38.b"
    w.execute([k_v for k_v in opt_b if k_v[0] != "name"], chr_c)

    assert "chr_border_compacts_militarized_path" in chr_c["flags"]
    assert "chr_border_compacts_diplomatic_path" not in chr_c["flags"]
    assert "chr_border_doctrine_confirmed" in chr_c["flags"]
    assert w.swaps == [["chr_missions_2_frontier"]]
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_frontier"]
    assert w.events == [("CHR", "chr_flavor.10")]

    # Downstream frontier branch progression and chr_flavor.37 alignment.
    w.complete_mission("chr_missions_2_frontier", "chr_frontier_garrisons", chr_c)
    assert "chr_border_branch_selected" in chr_c["flags"]
    assert "chr_frontier_branch_taken" in chr_c["flags"]
    assert "chr_diplomatic_branch_taken" not in chr_c["flags"]

    w.complete_mission("chr_missions_2_frontier", "chr_muscovy_auxiliaries_mission", chr_c)
    assert "chr_muscovite_path_stage1" in chr_c["flags"]

    ev37 = _find_event("chr_flavor.37")
    ev37_opts = _event_options(ev37)
    allowed_37 = [dict(o)["name"] for o in ev37_opts if w.gate(dict(o)["trigger"], chr_c)]
    assert allowed_37 == ["chr_flavor.37.b"], allowed_37


def test_save_load_on_startup() -> None:
    ev38 = _find_event("chr_flavor.38")
    opt_a, opt_b = _event_options(ev38)

    # 1. Reload before chr_border_compacts completed: placeholder stays, no event.
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    w.run_on_startup(chr_c)
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_branch_placeholder"]
    assert w.swaps == [] and w.events == []

    # 2. Reload after Option A confirmed: diplomatic branch stays, no swap/event spam.
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    w.complete_mission("chr_missions_2", "chr_border_compacts", chr_c)
    w.execute([kv for kv in opt_a if kv[0] != "name"], chr_c)
    w.swaps.clear()
    w.events.clear()
    w.run_on_startup(chr_c)
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_diplomatic"]
    assert w.swaps == [] and w.events == []

    # 3. Reload after Option B confirmed: frontier branch stays, no swap/event spam.
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    w.complete_mission("chr_missions_2", "chr_border_compacts", chr_c)
    w.execute([kv for kv in opt_b if kv[0] != "name"], chr_c)
    w.swaps.clear()
    w.events.clear()
    w.run_on_startup(chr_c)
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_frontier"]
    assert w.swaps == [] and w.events == []

    # 4. Legacy save with diplomatic follow-up completed & stale flipped flag -> restored.
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    chr_c["completed_missions"].update({"chr_border_compacts", "chr_diplomatic_network"})
    chr_c["flags"]["chr_border_compacts_militarized_path"] = 0
    w.run_on_startup(chr_c)
    assert "chr_border_doctrine_confirmed" in chr_c["flags"]
    assert "chr_border_compacts_diplomatic_path" in chr_c["flags"]
    assert "chr_border_compacts_militarized_path" not in chr_c["flags"]
    assert w.swaps == [["chr_missions_2_diplomatic"]]
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_diplomatic"]
    assert w.events == []

    # 5. Legacy save with frontier follow-up completed & stale flipped flag -> restored.
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    chr_c["completed_missions"].update({"chr_border_compacts", "chr_frontier_garrisons"})
    chr_c["flags"]["chr_border_compacts_diplomatic_path"] = 0
    w.run_on_startup(chr_c)
    assert "chr_border_doctrine_confirmed" in chr_c["flags"]
    assert "chr_border_compacts_militarized_path" in chr_c["flags"]
    assert "chr_border_compacts_diplomatic_path" not in chr_c["flags"]
    assert w.swaps == [["chr_missions_2_frontier"]]
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_frontier"]
    assert w.events == []

    # 6. Legacy ambiguous save (chr_border_compacts completed, neither follow-up done):
    # on_startup prompts chr_flavor.38, and picking an option swaps cleanly without
    # re-firing chr_flavor.10 because chr_border_doctrine_confirmed is set.
    w = ChrBranchWorld()
    chr_c = w.country("CHR")
    chr_c["completed_missions"].add("chr_border_compacts")
    w.run_on_startup(chr_c)
    assert "chr_border_compacts_fired" in chr_c["flags"]
    assert "chr_border_doctrine_confirmed" in chr_c["flags"]
    assert w.events == [("CHR", "chr_flavor.38")]
    w.events.clear()
    w.swaps.clear()
    w.execute([kv for kv in opt_a if kv[0] != "name"], chr_c)
    assert w.active_slot2_branches(chr_c) == ["chr_missions_2_diplomatic"]
    assert w.swaps == [["chr_missions_2_diplomatic"]]
    assert w.events == []


def main() -> int:
    test_before_choice()
    test_after_option_a_diplomatic()
    test_after_option_b_frontier()
    test_save_load_on_startup()
    print("CHR BRANCH SWITCHING PASS: placeholder before choice, Options A & B swap_non_generic_missions, "
          "and save/load on_startup restoration verified (source model, not EU4 runtime).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
