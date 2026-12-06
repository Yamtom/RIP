"""Every country the mod declares has a flag the game can draw.

Siryi Klyn and Zelenyi Klyn could be released as countries and had none.
"""
from __future__ import annotations

import re
import struct
import sys

from clausewitz_testlib import ROOT


def main() -> int:
    tags = []
    for path in sorted((ROOT / "common/country_tags").glob("*.txt")):
        text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
        tags += re.findall(r'(?m)^\s*([A-Z0-9]{3})\s*=\s*"', text)

    failures = [] if tags else ["no country tags found"]
    for tag in tags:
        flag = ROOT / f"gfx/flags/{tag}.tga"
        if not flag.is_file():
            failures.append(f"{tag}: no gfx/flags/{tag}.tga")
            continue
        header = flag.read_bytes()[:18]
        if header[2] not in (2, 10) or struct.unpack_from("<HH", header, 12) != (128, 128) or header[16] not in (24, 32):
            failures.append(f"{tag}: the flag is not a 128x128 24- or 32-bit TGA")

    for failure in failures:
        print(f"FAIL: {failure}")
    if failures:
        return 1
    print(f"COUNTRY FLAGS PASS: {len(tags)} mod tags have a flag")
    return 0


if __name__ == "__main__":
    sys.exit(main())
