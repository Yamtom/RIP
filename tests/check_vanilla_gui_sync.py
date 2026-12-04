"""Allowed differences of the two full-file GUI replacements against vanilla 1.37.x.

`interface/countrygovernmentview.gui` and `interface/countryreligionview.gui`
replace the vanilla files of the same name, so nothing the game patches in them
reaches the mod unless somebody carries it over.

What the check proves
  1. Every named vanilla element is still there, under the same parent, with the
     same type and the same own attributes, and vanilla siblings keep their
     order. The few deliberate changes are listed below with their reason.
  2. Everything the mod adds sits in a subtree whose root is named `rip_*`, so a
     vanilla update can be merged without guessing which block is ours.

A new vanilla patch, or an unreviewed edit, shows up as a named difference.

Static only: it says nothing about how a panel looks or clicks in game. Without
an installed EU4 1.37.x it skips instead of guessing.
"""
from __future__ import annotations

import collections
import sys

from check_vanilla_mission_sync import dump, parse
from clausewitz_testlib import read, vanilla_read

FILES = ("interface/countrygovernmentview.gui", "interface/countryreligionview.gui")

# (file, element path) -> (attributes only vanilla has, attributes only the mod has, reason)
_NATIVE_CONTROLS = ((), (("scripted", "yes"),), "lets common/custom_gui hide it for the RIP churches")
REVIEWED_CHANGES = {
    (FILES[1], "countryreligionview_provincelistitem/name"):
        ((("maxWidth", "135"),), (("maxWidth", "140"),), "wider province names in the religion list"),
    (FILES[1], "countryreligionview/orthodox_specific_window/low_patriarch_authority"): _NATIVE_CONTROLS,
    (FILES[1], "countryreligionview/orthodox_specific_window/high_patriarch_authority"): _NATIVE_CONTROLS,
    (FILES[1], "countryreligionview/orthodox_specific_window/current_patriarch_authority_text"): _NATIVE_CONTROLS,
}


def name_of(value) -> str | None:
    if not isinstance(value, list):
        return None
    for key, child in value:
        if key and key.lower() == "name" and not isinstance(child, list):
            return child.strip('"')
    return None


def elements(items, path: str = "", out=None) -> dict:
    """path -> (element type, own attributes). Insertion order is file order."""
    out = {} if out is None else out
    seen: collections.Counter = collections.Counter()
    for key, value in items:
        name = name_of(value)
        if name is None:
            if key and key.lower() == "guitypes":
                elements(value, path, out)
            continue
        seen[name] += 1
        ident = name if seen[name] == 1 else f"{name}#{seen[name]}"
        full = f"{path}/{ident}" if path else ident
        own = tuple((k, dump(v) if isinstance(v, list) else v) for k, v in value if name_of(v) is None)
        out[full] = (key, own)
        elements(value, full, out)
    return out


def parent_of(path: str) -> str:
    return path.rsplit("/", 1)[0] if "/" in path else ""


def siblings(tree: dict, keep) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for path in tree:
        if path in keep:
            result.setdefault(parent_of(path), []).append(path)
    return result


def drift(relative: str, mod_text: str, vanilla_text: str) -> list[str]:
    problems: list[str] = []
    mod, vanilla = elements(parse(mod_text)), elements(parse(vanilla_text))
    for path in vanilla:
        if path not in mod:
            problems.append(f"{relative}: vanilla element missing: {path}")
    for path in mod:
        if path in vanilla:
            continue
        parent = parent_of(path)
        if parent and parent not in vanilla:
            continue  # inside an added subtree; its root is judged on its own
        if not path.rsplit("/", 1)[-1].startswith("rip_"):
            problems.append(f"{relative}: addition not namespaced rip_*: {path}")
    for path in vanilla:
        if path not in mod:
            continue
        (old_type, old), (new_type, new) = vanilla[path], mod[path]
        if old_type != new_type:
            problems.append(f"{relative}: {path} changed type {old_type} -> {new_type}")
        gone = tuple((collections.Counter(old) - collections.Counter(new)).elements())
        came = tuple((collections.Counter(new) - collections.Counter(old)).elements())
        reviewed = REVIEWED_CHANGES.get((relative, path))
        if reviewed:
            if (gone, came) != reviewed[:2]:
                problems.append(f"{relative}: {path} no longer matches its reviewed change")
        elif gone or came:
            problems.append(f"{relative}: {path} differs from vanilla: was {gone}, now {came}")
        elif old != new:
            problems.append(f"{relative}: {path} reorders its own attributes")
    shared = set(mod) & set(vanilla)
    mod_order = siblings(mod, shared)
    for parent, order in siblings(vanilla, shared).items():
        if mod_order.get(parent) != order:
            problems.append(f"{relative}: vanilla children of {parent or 'guiTypes'} are reordered")
    for (file, path) in REVIEWED_CHANGES:
        if file == relative and path not in vanilla:
            problems.append(f"{relative}: reviewed change names a path vanilla no longer has: {path}")
    return problems


def self_test(mod: dict[str, str], vanilla: dict[str, str]) -> list[str]:
    """Damaged copies must be caught; returns the labels that were not."""
    misses = []
    relative = FILES[1]
    text = mod[relative]

    def expect(label: str, damaged: str) -> None:
        assert damaged != text, f"mutation did not apply: {label}"
        if not drift(relative, damaged, vanilla[relative]):
            misses.append(label)

    name = '"current_patriarch_authority_text"'
    assert name in text
    expect("renamed vanilla element", text.replace(name, '"rip_renamed_text"', 1))
    expect("addition without the rip_ prefix",
           text.replace('"rip_church_gc_panel"', '"church_gc_panel"', 1))
    expect("vanilla attribute edited", text.replace("maxWidth = 140", "maxWidth = 200", 1))
    expect("reviewed change reverted", text.replace("maxWidth = 140", "maxWidth = 135", 1))
    first, second = '"low_patriarch_authority"', '"high_patriarch_authority"'
    swapped = text.replace(first, "\0", 1).replace(second, first, 1).replace("\0", second, 1)
    expect("two vanilla siblings swapped", swapped)
    return misses


def main() -> int:
    vanilla = {relative: vanilla_read(relative) for relative in FILES}
    if None in vanilla.values():
        print("VANILLA GUI SYNC SKIP: no installed EU4 1.37.x")
        return 0
    mod = {relative: read(relative) for relative in FILES}
    failures = [item for relative in FILES for item in drift(relative, mod[relative], vanilla[relative])]
    failures += [f"self-test: damaged variant not caught: {label}" for label in self_test(mod, vanilla)]
    if failures:
        print("VANILLA GUI SYNC FAILED:")
        for item in failures:
            print(" ", item)
        return 1
    counts = ", ".join(
        f"{relative.rsplit('/', 1)[-1]}: {len(elements(parse(vanilla[relative])))} vanilla elements kept"
        for relative in FILES)
    print(f"VANILLA GUI SYNC PASS: {counts}; {len(REVIEWED_CHANGES)} reviewed changes; "
          "additions are rip_*; 5 damaged variants caught")
    return 0


if __name__ == "__main__":
    sys.exit(main())
