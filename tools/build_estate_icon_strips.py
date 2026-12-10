"""Extend the installed estate atlases with a new frame for the Magnates."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from clausewitz_testlib import vanilla_root

SOURCE = "art_src/interface/estates/magnates.png"
FRAMES = 15
EDGE = 44
STRIPS = ("estates_icons.dds", "estates_icons_colour-stroke.dds")


def make_strip(donor, source, outlined):
    from PIL import Image, ImageFilter

    assert donor.height == EDGE and donor.width in (649, 657), donor.size
    atlas = Image.new("RGBA", (EDGE * (FRAMES + 1), EDGE))
    # EU4 shares two slightly different atlas widths across the same frame count.
    # Center each vanilla frame on an integer grid, leaving each frame's pixels intact.
    edges = [round(i * donor.width / FRAMES) for i in range(FRAMES + 1)]
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        frame = donor.crop((left, 0, right, EDGE))
        atlas.paste(frame, (i * EDGE + (EDGE - frame.width) // 2, 0))

    icon = Image.new("RGBA", (EDGE, EDGE))
    art = source.convert("RGBa")
    art.thumbnail((35, 35), Image.Resampling.LANCZOS)
    art = art.convert("RGBA")
    icon.paste(art, ((EDGE - art.width) // 2, (EDGE - art.height) // 2))
    if outlined:
        stroke = Image.new("RGBA", icon.size, (223, 175, 98))
        stroke.putalpha(icon.getchannel("A").filter(ImageFilter.MaxFilter(3)))
        icon = Image.alpha_composite(stroke, icon)
    atlas.paste(icon, (EDGE * FRAMES, 0))
    return atlas


def main():
    import io

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    vanilla = vanilla_root()
    if vanilla is None:
        return 0 if args.check else 1

    from PIL import Image

    source = Image.open(ROOT / SOURCE).convert("RGBA")
    failed = []
    for index, name in enumerate(STRIPS):
        with Image.open(vanilla / "gfx/interface" / name) as donor:
            atlas = make_strip(donor.convert("RGBA"), source, outlined=index == 1)
        payload = io.BytesIO()
        atlas.save(payload, format="DDS")
        path = ROOT / "gfx/interface" / f"rip_{name}"
        if args.check:
            if not path.is_file() or path.read_bytes() != payload.getvalue():
                failed.append(path.name)
        else:
            path.write_bytes(payload.getvalue())
    if failed:
        print("STALE: " + ", ".join(failed))
        return 1
    print("Estate icon strips: 16 frames in both atlases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
