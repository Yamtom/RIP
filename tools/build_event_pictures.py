"""Compile the original event illustrations into 512x132 DXT1 DDS textures.

Requires Pillow and NumPy. Use --check to compare the generated textures with
the files already in the mod.
"""

from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
import struct

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "art_src" / "event_pictures"
TARGET_DIR = ROOT / "gfx" / "event_pictures" / "event_pictures_rip"
SIZE = (512, 132)
DXT1_BYTES = 128 + (SIZE[0] // 4) * (SIZE[1] // 4) * 8
MAX_MEAN_SATURATION = 0.45
TARGET_SATURATION = 0.40

STYLE_PROMPT_BLOCK = (
    "Historical event illustration, hand-drawn black and dark-brown ink "
    "on aged warm ochre parchment. Etching-like linework, varied contour "
    "weight, dense parallel hatching and selective cross-hatching. "
    "Restrained sepia monochrome, parchment showing through the highlights. "
    "Simplified distant scenery, strong readable silhouettes, subtle paper "
    "stains and irregular darkened edges. Wide shallow panoramic composition, "
    "aspect ratio 128:33, readable at 512 x 132 pixels. "
    "No lettering, captions, decorative border, or interface elements."
)

# Each original has a different lower edge to its illustrated band.
ART = {
    "kish_fire": (0.78, 0.5, 0.0),
    "khmelnytsky_muster": (0.78, 0.5, 0.0),
    "south_ukraine_zaporozhian_autonomy_charter": (0.785, 0.4),
    "south_ukraine_imperial_frontier_reform": (0.785, 0.25),
    "hetmanate_little_russian_collegium": (0.815, 0.5),
    "kyiv_orthodox_printing_press": (0.845, 0.5),
    "jewish_estate_invite_merchants": (0.775, 0.5),
}


def _pack_rgb565(rgb: np.ndarray) -> np.ndarray:
    r = (rgb[:, 0] * 31 + 127) // 255
    g = (rgb[:, 1] * 63 + 127) // 255
    b = (rgb[:, 2] * 31 + 127) // 255
    return ((r << 11) | (g << 5) | b).astype(np.uint16)


def _unpack_rgb565(colors: np.ndarray) -> np.ndarray:
    c32 = colors.astype(np.int32)
    r5 = (c32 >> 11) & 0x1F
    g6 = (c32 >> 5) & 0x3F
    b5 = c32 & 0x1F
    r = (r5 << 3) | (r5 >> 2)
    g = (g6 << 2) | (g6 >> 4)
    b = (b5 << 3) | (b5 >> 2)
    return np.stack([r, g, b], axis=-1).astype(np.float32)


def encode_dxt1_dds(image: Image.Image) -> bytes:
    """Encode an opaque RGB image whose dimensions are multiples of 4 into DXT1 DDS."""
    width, height = image.size
    if width % 4 != 0 or height % 4 != 0:
        raise ValueError(f"DXT1 dimensions must be multiples of 4, got {width}x{height}")
    arr = np.asarray(image.convert("RGB"), dtype=np.float32)
    blocks = (
        arr.reshape(height // 4, 4, width // 4, 4, 3)
        .transpose(0, 2, 1, 3, 4)
        .reshape(-1, 16, 3)
    )
    lo = blocks.min(axis=1)
    hi = blocks.max(axis=1)
    inset = (hi - lo) / 16.0
    cmax = np.clip(np.round(hi - inset), 0, 255).astype(np.int32)
    cmin = np.clip(np.round(lo + inset), 0, 255).astype(np.int32)

    c0 = _pack_rgb565(cmax)
    c1 = _pack_rgb565(cmin)
    swap = c0 < c1
    c0_fixed = np.where(swap, c1, c0)
    c1_fixed = np.where(swap, c0, c1)

    p0 = _unpack_rgb565(c0_fixed)
    p1 = _unpack_rgb565(c1_fixed)
    p2 = (2.0 * p0 + p1) / 3.0
    p3 = (p0 + 2.0 * p1) / 3.0
    palette = np.stack([p0, p1, p2, p3], axis=1)

    diff = blocks[:, :, None, :] - palette[:, None, :, :]
    dist = np.sum(diff * diff, axis=-1)
    best = np.argmin(dist, axis=-1).astype(np.uint32)
    # When c0 == c1, index 3 would decode as transparent in DXT1; force index 0 for opaque flat blocks.
    best = np.where(c0_fixed[:, None] == c1_fixed[:, None], 0, best)
    shifts = (np.arange(16, dtype=np.uint32) * 2)[None, :]
    packed_idx = np.bitwise_or.reduce(best << shifts, axis=1)

    out_blocks = np.empty(
        c0_fixed.shape[0], dtype=np.dtype([("c0", "<u2"), ("c1", "<u2"), ("idx", "<u4")])
    )
    out_blocks["c0"] = c0_fixed
    out_blocks["c1"] = c1_fixed
    out_blocks["idx"] = packed_idx

    linear_size = (width // 4) * (height // 4) * 8
    header = struct.pack(
        "<4s7I44s2I4s5I5I",
        b"DDS ",
        124,
        0x81007,
        height,
        width,
        linear_size,
        0,
        0,
        b"\0" * 44,
        32,
        0x4,
        b"DXT1",
        0,
        0,
        0,
        0,
        0,
        0x1000,
        0,
        0,
        0,
        0,
    )
    return header + out_blocks.tobytes()


def compile_art(source: Path, bottom: float, horizontal_center: float, top: float = 0.14) -> bytes:
    with Image.open(source) as image:
        if image.format != "PNG" or image.width < SIZE[0] or image.height < SIZE[1]:
            raise ValueError(f"{source}: expected a PNG at least {SIZE[0]}x{SIZE[1]}")
        crop = image.convert("RGB").crop(
            (0, round(image.height * top), image.width, round(image.height * bottom))
        )
        framed = ImageOps.fit(
            crop, SIZE, method=Image.Resampling.LANCZOS, centering=(horizontal_center, 0.5)
        )
        mean_sat = float(np.asarray(framed.convert("HSV"), dtype=np.float32)[:, :, 1].mean() / 255.0)
        if mean_sat > MAX_MEAN_SATURATION:
            framed = ImageEnhance.Color(framed).enhance(TARGET_SATURATION / mean_sat)
        data = encode_dxt1_dds(framed)

    if len(data) != DXT1_BYTES or data[:4] != b"DDS " or data[84:88] != b"DXT1":
        raise ValueError(f"{source}: DDS encoder did not produce 512x132 DXT1")
    with Image.open(BytesIO(data)) as decoded:
        if decoded.size != SIZE or decoded.convert("RGBA").getchannel("A").getextrema() != (255, 255):
            raise ValueError(f"{source}: generated DDS failed size or opacity validation")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report stale output without writing it")
    args = parser.parse_args()
    stale = []
    for stem, crop in ART.items():
        source = SOURCE_DIR / f"{stem}.png"
        target = TARGET_DIR / f"rip_gfx_event_{stem}_art_eventPicture.dds"
        data = compile_art(source, *crop)
        if not target.is_file() or target.read_bytes() != data:
            stale.append(target.relative_to(ROOT))
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
    if args.check and stale:
        for path in stale:
            print(f"STALE: {path}")
        return 1
    print(f"{'CHECKED' if args.check else 'GENERATED'}: {len(ART)} event pictures; {len(stale)} changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
