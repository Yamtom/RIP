"""Build and verify the 512x512 Steam Workshop thumbnail from art_src/thumbnail/cover_master.png.

Usage:
    python -B tools/build_thumbnail.py
    python -B tools/build_thumbnail.py --check
"""
from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MASTER_PATH = ROOT / "art_src" / "thumbnail" / "cover_master.png"
TARGET_PATH = ROOT / "thumbnail.png"
SIZE = (512, 512)
MAX_STEAM_BYTES = 1_000_000

FONT_CANDIDATES = (
    Path("C:/Windows/Fonts/palab.ttf"),
    Path("C:/Windows/Fonts/georgiab.ttf"),
    Path("C:/Windows/Fonts/timesbd.ttf"),
)


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if path.is_file():
            return ImageFont.truetype(str(path), size=size)
    raise FileNotFoundError(f"No serif bold font found among {FONT_CANDIDATES}")


def _fit_font(draw: ImageDraw.ImageDraw, text: str, start_size: int, max_width: int) -> ImageFont.FreeTypeFont:
    for pt in range(start_size, 15, -1):
        font = _load_font(pt)
        left, _, right, _ = draw.textbbox((0, 0), text, font=font)
        if right - left <= max_width:
            return font
    return _load_font(16)


def _draw_shadowed_centered(
    base: Image.Image,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
) -> tuple[Image.Image, int]:
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    left, top, right, bottom = sdraw.textbbox((0, 0), text, font=font)
    x = (base.width - (right - left)) // 2 - left
    ty = y - top
    sdraw.text((x + 2, ty + 2), text, font=font, fill=(10, 8, 6, 225))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=1.8))

    fg = Image.new("RGBA", base.size, (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(fg)
    fdraw.text((x, ty), text, font=font, fill=fill)

    combined = Image.alpha_composite(base, shadow)
    combined = Image.alpha_composite(combined, fg)
    return combined, bottom - top


def render() -> Image.Image:
    with Image.open(MASTER_PATH) as master:
        base = master.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)

    arr = np.asarray(base, dtype=np.float32)
    ys = np.arange(SIZE[1], dtype=np.float32)[:, None, None]
    t = np.maximum(150.0 - ys, 0.0) / 150.0
    scrim = 0.58 * (t ** 1.35)
    dark = np.array([14.0, 12.0, 10.0], dtype=np.float32)
    blended = np.clip(arr * (1.0 - scrim) + dark * scrim, 0.0, 255.0).astype(np.uint8)
    canvas = Image.fromarray(blended, mode="RGB").convert("RGBA")

    # Subtle gilded double-line EU4 border frame with corner squares.
    frame = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(frame)
    w, h = SIZE
    fdraw.rectangle((6, 6, w - 7, h - 7), outline=(188, 152, 84, 235), width=2)
    fdraw.rectangle((11, 11, w - 12, h - 12), outline=(126, 98, 52, 220), width=1)
    for cx, cy in ((8, 8), (w - 9, 8), (8, h - 9), (w - 9, h - 9)):
        fdraw.rectangle((cx - 3, cy - 3, cx + 3, cy + 3), fill=(188, 152, 84, 240))
    canvas = Image.alpha_composite(canvas, frame)

    probe = ImageDraw.Draw(canvas)
    line1 = "ALTERNATIVE RUTHENIAN"
    line2 = "IMMERSION PACK"
    font1 = _fit_font(probe, line1, start_size=34, max_width=436)
    font2 = _fit_font(probe, line2, start_size=30, max_width=400)

    gold_fill = (240, 206, 126, 255)
    canvas, h1 = _draw_shadowed_centered(canvas, line1, 24, font1, gold_fill)
    y2 = 24 + h1 + 9
    canvas, h2 = _draw_shadowed_centered(canvas, line2, y2, font2, gold_fill)

    # Ornamental divider line + central diamond below title.
    div_y = y2 + h2 + 12
    orn = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(orn)
    cx = w // 2
    odraw.line((cx - 118, div_y + 1, cx - 10, div_y + 1), fill=(10, 8, 6, 180), width=2)
    odraw.line((cx + 10, div_y + 1, cx + 118, div_y + 1), fill=(10, 8, 6, 180), width=2)
    odraw.line((cx - 118, div_y, cx - 10, div_y), fill=(214, 178, 102, 220), width=1)
    odraw.line((cx + 10, div_y, cx + 118, div_y), fill=(214, 178, 102, 220), width=1)
    odraw.polygon(
        [(cx, div_y - 4), (cx + 5, div_y), (cx, div_y + 4), (cx - 5, div_y)],
        fill=(240, 206, 126, 235),
        outline=(126, 98, 52, 235),
    )
    canvas = Image.alpha_composite(canvas, orn)
    return canvas.convert("RGB")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify thumbnail.png matches cover_master.png")
    args = parser.parse_args()

    expected = render()
    if args.check:
        if not TARGET_PATH.is_file():
            print(f"STALE: {TARGET_PATH.name} missing")
            return 1
        size_bytes = TARGET_PATH.stat().st_size
        if size_bytes >= MAX_STEAM_BYTES:
            print(f"STALE: {TARGET_PATH.name} exceeds {MAX_STEAM_BYTES} bytes ({size_bytes})")
            return 1
        with Image.open(TARGET_PATH) as current:
            if current.size != SIZE or current.convert("RGB").tobytes() != expected.tobytes():
                print(f"STALE: {TARGET_PATH.name}")
                return 1
        print(f"CHECKED: thumbnail.png ({SIZE[0]}x{SIZE[1]}, {size_bytes:,} bytes)")
        return 0

    buf = BytesIO()
    expected.save(buf, format="PNG", optimize=True)
    payload = buf.getvalue()
    if len(payload) >= MAX_STEAM_BYTES:
        raise ValueError(f"Rendered thumbnail too large for Steam ({len(payload)} bytes)")
    TARGET_PATH.write_bytes(payload)
    print(f"GENERATED: thumbnail.png ({SIZE[0]}x{SIZE[1]}, {len(payload):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
