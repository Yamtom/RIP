#!/usr/bin/env python3
"""The Great Rada preview buttons on the mission screen.

interface/countrymissionsview.gui is vanilla's file plus one marked block; every
button in that block needs its custom_button, sprite and tooltip, and a button
without a window element (or the reverse) is silently never drawn.
Static only.
"""
import re
import sys
from pathlib import Path

from clausewitz_testlib import ROOT, vanilla_root

BEGIN = "# RIP: begin Great Rada course previews"
END = "# RIP: end Great Rada course previews"


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8-sig", errors="strict").replace("\r\n", "\n")


def main():
    gui = read("interface/countrymissionsview.gui")
    assert gui.count(BEGIN) == 1 and gui.count(END) == 1, "marked block missing"
    head, rest = gui.split(BEGIN)
    block, tail = rest.split(END)

    window = re.findall(r'name = "(\w+)"', block)
    scripted = re.findall(r"name = (\w+)", read("common/custom_gui/rip_zaz_rada_previews.txt"))
    assert len(window) == len(set(window)) == 12, window
    assert sorted(window) == sorted(scripted), set(window) ^ set(scripted)

    sprites = set(re.findall(r'name = "(GFX_\w+)"', read("interface/RIP_ZAZ_rada_previews.gfx")))
    for sprite in re.findall(r'quadTextureSprite = "(GFX_rip_\w+)"', block):
        assert sprite in sprites, sprite
    for texture in re.findall(r'texturefile = "([^"]+)"', read("interface/RIP_ZAZ_rada_previews.gfx")):
        assert (ROOT / texture).is_file(), texture

    english = read("localisation/RIP_ZAZ_realm_l_english.yml")
    for key in re.findall(r"tooltip = (\w+)", read("common/custom_gui/rip_zaz_rada_previews.txt")):
        assert f"\n {key}:" in english, key

    vanilla = vanilla_root()
    if vanilla is None:
        print("SKIP vanilla sync: the installed game was not found")
    else:
        original = (Path(vanilla) / "interface/countrymissionsview.gui").read_text(
            encoding="utf-8-sig").replace("\r\n", "\n")
        assert head.rstrip(" \t") + tail[1:] == original, "the override drifted from vanilla"
    print("ZAZ RADA PREVIEW CHECK PASS: 6 courses, 12 buttons. Static only.")


if __name__ == "__main__":
    sys.exit(main())
