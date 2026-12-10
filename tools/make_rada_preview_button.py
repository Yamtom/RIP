"""The sixth branch preview button ("VI") for the Great Rada courses.

Vanilla draws I-V only. The numeral is vanilla's own "IV" with the two glyphs
swapped. Needs Pillow and the installed game:
    python tools/make_rada_preview_button.py
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
EU4 = Path(os.environ.get("EU4_DIR", r"D:\Programs Files(x86)\Steam\steamapps\common\Europa Universalis IV"))


def main():
    for suffix in ("", "_highlighted"):
        four = Image.open(EU4 / "gfx/interface/missions" / f"preview_branch_button_4{suffix}.dds").convert("RGBA")
        # the clean tile is, pixel by pixel, the middle value of the five vanilla buttons
        others = [Image.open(EU4 / "gfx/interface/missions" / f"preview_branch_button_{n}{suffix}.dds").convert("RGBA")
                  for n in range(1, 6)]
        six = four.copy()
        mask = Image.new("L", four.size, 0)
        for x in range(8, 35):
            for y in range(8, 34):
                tile = [p for p in (o.getpixel((x, y)) for o in others) if not (p[0] > 150 and p[1] > 100 and p[2] < 130)]
                tile.sort(key=lambda p: sum(p[:3]))
                six.putpixel((x, y), tile[(len(tile) - 1) * 3 // 4] if tile else four.getpixel((7, y)))
                r, g, b, _ = four.getpixel((x, y))
                if r > 150 and g > 100 and b < 130:
                    mask.putpixel((x, y), 255)
        mask = mask.filter(ImageFilter.MaxFilter(3))
        for left, right, target in ((18, 35, 9), (9, 18, 25)):  # V first, then I
            six.paste(four.crop((left, 0, right, 42)), (target, 0), mask.crop((left, 0, right, 42)))
        out = ROOT / "gfx/interface/rip_mission_buttons" / f"rip_preview_branch_button_6{suffix}.dds"
        out.parent.mkdir(parents=True, exist_ok=True)
        six.save(out)
        print("written", out.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())
