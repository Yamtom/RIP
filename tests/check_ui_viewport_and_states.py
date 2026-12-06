"""Static viewport/scale geometry and state/save-persistence contracts for Church, Government, and Intro UI.

Mathematical bounds cover 1366x768, 1920x1080 (scales 1.0x..1.4x), and 2560x1440 (scales 1.0x..1.5x).
Live EU4 rendering, mouse click hit-testing, and in-game save/load round-trips remain runtime-unverified
when EU4 cannot open a D3D9 device inside this agent session.
"""
from __future__ import annotations

import re

from church_testlib import World, parse
from clausewitz_testlib import ROOT, named_block, read


VIEWPORTS = (
    ("1366x768@1.0x", 1366, 768, 1.0),
    ("1920x1080@1.0x", 1920, 1080, 1.0),
    ("1920x1080@1.1x", 1920, 1080, 1.1),
    ("1920x1080@1.2x", 1920, 1080, 1.2),
    ("1920x1080@1.3x", 1920, 1080, 1.3),
    ("1920x1080@1.4x", 1920, 1080, 1.4),
    ("2560x1440@1.0x", 2560, 1440, 1.0),
    ("2560x1440@1.25x", 2560, 1440, 1.25),
    ("2560x1440@1.5x", 2560, 1440, 1.5),
)


def top_windows(tree, root_name):
    for kind, body in tree:
        if kind != "guiTypes":
            continue
        for ckind, cbody in body:
            if ckind == "windowType" and dict(cbody).get("name") == root_name:
                return dict(cbody), cbody
    raise KeyError(root_name)


def resolve_y(child_entries, eff_height):
    d = dict(child_entries)
    pos = dict(d.get("position", []))
    y = int(pos["y"]) if "y" in pos else None
    for k, v in child_entries:
        if k != "if_resolution":
            continue
        ir = dict(v)
        max_h = int(ir["max_height"]) if "max_height" in ir else None
        min_h = int(ir["min_height"]) if "min_height" in ir else None
        if (max_h is None or eff_height <= max_h) and (min_h is None or eff_height >= min_h):
            y = int(dict(ir["position"])["y"])
    assert y is not None
    return int(pos["x"]) if "x" in pos else int(dict(dict(child_entries)["if_resolution"])["position"][0][1]), y


def check_viewport_bounds():
    checked_panels = 0
    for gui_file, root_name, max_right in (
        ("interface/countryreligionview.gui", "countryreligionview", 1024),
        ("interface/countrygovernmentview.gui", "countrygovernmentview", 1024),
    ):
        tree = parse(read(gui_file))
        root_dict, root_body = top_windows(tree, root_name)
        root_y = int(dict(root_dict["position"])["y"])
        assert root_y == 140, (gui_file, root_y)

        rip_children = [
            (dict(b)["name"], dict(b), b)
            for k, b in root_body
            if k == "windowType" and dict(b).get("name", "").startswith("rip_")
        ]
        assert rip_children, gui_file
        for name, d, b in rip_children:
            sz = dict(d["size"])
            w, h = int(sz["x"]), int(sz["y"])
            checked_panels += 1
            for label, phys_w, phys_h, scale in VIEWPORTS:
                eff_w = phys_w / scale
                eff_h = phys_h / scale
                x, y = resolve_y(b, int(eff_h))
                assert 0 <= x and x + w <= max_right <= eff_w, (label, gui_file, name, x, w)
                abs_top = root_y + y
                abs_bot = abs_top + h
                assert 0 <= abs_top, (label, gui_file, name, abs_top)
                assert abs_bot <= eff_h + 1e-6, (label, gui_file, name, abs_bot, eff_h)

    prov_tree = parse(read("interface/provinceview.gui"))
    _, prov_body = top_windows(prov_tree, "provinceview")
    prov_win = next(b for k, b in prov_body if k == "windowType" and dict(b).get("name") == "province_window")
    rite_panel = next(dict(b) for k, b in prov_win if k == "windowType" and dict(b).get("name") == "rip_church_rite_panel")
    sz = dict(rite_panel["size"])
    pos = dict(rite_panel["position"])
    assert int(pos["x"]) == 480 and int(sz["x"]) == 475 and int(sz["y"]) == 327
    # Width must stay inside even the tightest supported effective width (1366).
    assert int(pos["x"]) + int(sz["x"]) <= 1366
    checked_panels += 1
    return checked_panels


def check_state_and_save_persistence():
    # 1. Intro event persists rip_intro_seen across save/load and skips AI / non-targets.
    hook = named_block(read("common/on_actions/RIP_shared_intro_on_actions.txt"), "on_startup")
    assert "rip_intro.1" in hook
    ev = dict(parse(read("events/RIP_shared_ruthenian_Intro.txt")))["country_event"]
    ev_fields = dict(ev)
    assert ("NOT", [("has_country_flag", "rip_intro_seen")]) in ev_fields["trigger"]
    assert ev_fields["immediate"] == [("set_country_flag", "rip_intro_seen")]
    w = World()
    c = w.country("KIE")
    assert w.gate(ev_fields["trigger"], c)
    w.execute(ev_fields["immediate"], c)
    assert "rip_intro_seen" in c["flags"]
    assert not w.gate(ev_fields["trigger"], c), "save/load reload must not re-fire rip_intro.1"

    # 2. Church controls: reversible country & province flags persist in savegame, zero resource mutation on view toggles.
    church_ctrl = read("common/custom_gui/RIP_church_controls.txt")
    assert "set_country_flag = rip_church_gc_window_open" in church_ctrl
    assert "clr_country_flag = rip_church_gc_window_open" in church_ctrl
    assert "set_province_flag = rip_church_rite_panel_hidden" in church_ctrl
    assert "clr_province_flag = rip_church_rite_panel_hidden" in church_ctrl
    for tab_fx in ("rip_church_gc_open_union_effect", "rip_church_gc_open_curia_effect", "rip_church_gui_open_parishes_effect"):
        w2 = World()
        c2 = w2.country("KIE", "greek_catholic")
        before = (c2["treasury"], c2["adm_power"], c2["dip_power"], c2["religion"])
        w2.run(tab_fx, c2)
        assert (c2["treasury"], c2["adm_power"], c2["dip_power"], c2["religion"]) == before

    # 3. Government status panels: read-only, page state uses rip_gov_page_0..2 flags only.
    gov_ctrl = read("common/custom_gui/rip_government_status.txt")
    assert not re.search(r"\b(set_variable|change_variable|add_country_modifier|add_treasury)\s*=", gov_ctrl)
    for page_flag in ("rip_gov_page_0", "rip_gov_page_1", "rip_gov_page_2"):
        assert page_flag in gov_ctrl


def main():
    panels = check_viewport_bounds()
    check_state_and_save_persistence()
    print(
        f"UI VIEWPORT & STATES PASS: {panels} panels checked across {len(VIEWPORTS)} viewport/scale profiles "
        "(1366x768, 1920x1080 1.0x..1.4x, 2560x1440 1.0x..1.5x) + save-flag persistence; "
        "live clicks, rendering, and save/load round-trip remain runtime-unverified"
    )


if __name__ == "__main__":
    main()
