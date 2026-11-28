"""Check encoding and balanced braces in every engine-loaded text file."""

from __future__ import annotations

import sys

from clausewitz_testlib import ROOT, brace_error


LOADED_DIRS = (
    "common",
    "customizable_localization",
    "decisions",
    "events",
    "history",
    "map",
    "missions",
)
# Interface files are parsed by the same reader: a BOM in a .gfx/.gui is logged
# as "Unexpected token" and, for a replaced vanilla window, ends in a startup crash.
INTERFACE_SUFFIXES = ("*.gfx", "*.gui")
# Mod descriptors are read by the same parser: a BOM gives "Incorrect MOD descriptor".
DESCRIPTOR_FILES = ("descriptor.mod",)


def main() -> int:
    failures: list[str] = []
    for directory in LOADED_DIRS:
        for path in sorted((ROOT / directory).rglob("*.txt")):
            raw = path.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                failures.append(
                    f"{path.relative_to(ROOT)}: UTF-8 BOM is not valid in Clausewitz data files"
                )
                continue
            error = brace_error(raw.decode(encoding="utf-8", errors="replace"))
            if error:
                failures.append(f"{path.relative_to(ROOT)}: {error}")

    for suffix in INTERFACE_SUFFIXES:
        for path in sorted((ROOT / "interface").rglob(suffix)):
            raw = path.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                failures.append(f"{path.relative_to(ROOT)}: UTF-8 BOM breaks the interface parser")
                continue
            error = brace_error(raw.decode(encoding="utf-8", errors="replace"))
            if error:
                failures.append(f"{path.relative_to(ROOT)}: {error}")

    for name in DESCRIPTOR_FILES:
        path = ROOT / name
        if path.exists() and path.read_bytes().startswith(b"\xef\xbb\xbf"):
            failures.append(f"{name}: UTF-8 BOM breaks the mod descriptor parser")

    # A localisation value is one physical line; a raw newline splits the key.
    import re
    # The engine reads [..] as a command, never as literal text, so the last
    # segment is a Get* command or a custom localisation this mod defines.
    custom = set()
    for path in (ROOT / "customizable_localization").rglob("*.txt"):
        custom.update(re.findall(r'(?m)^\s*name\s*=\s*"?(\w+)', path.read_text(encoding="cp1252", errors="replace")))
    for path in sorted((ROOT / "localisation").rglob("*.yml")):
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").split("\n"), 1):
            if (line.strip() and not line.lstrip().startswith("#")
                    and not re.match(r'^\s*[A-Za-z0-9_.\-]+:\d*\s+"', line)
                    and not re.match(r'^l_\w+:\s*$', line)):
                failures.append(f"{path.relative_to(ROOT)}:{number}: localisation line is not a key (split value?)")
            if line.lstrip().startswith("#"):
                continue
            for command in re.findall(r"\[([^\[\]]*)\]", line):
                last = command.split(".")[-1]
                # GovernmentName is vanilla's own command; its text comes with the vanilla-spelling overrides.
                if not last.startswith("Get") and last not in custom and last != "GovernmentName":
                    failures.append(f"{path.relative_to(ROOT)}:{number}: [{command}] is read as a command, not as text")

    if failures:
        print("Clausewitz brace failures:")
        for failure in failures:
            print(f"  {failure}")
        return 1

    print("Clausewitz data files are BOM-free and braces are balanced")
    return 0


if __name__ == "__main__":
    sys.exit(main())
