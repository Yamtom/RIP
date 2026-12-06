"""A mod string that vanilla also defines must actually be the one the game shows.

EU4 reads plain localisation files in name order and the later definition wins, while localisation/replace/
beats them all. A mod file whose name sorts before the vanilla file therefore loses without any message:
21 English strings (the Chernihiv ideas, the Polotsk names, the Grand Kniaz titles) never reached the screen.
The other languages kept theirs in replace/, where two of them also renamed vanilla content by accident.

    - no root-level mod key with its own text may lose to vanilla (needs the game, else SKIP);
    - the mod may not define the three keys that belong to vanilla governments and Tarascan ideas.
"""
from __future__ import annotations

import re
import sys

from clausewitz_testlib import ROOT, vanilla_root

LANGUAGES = ("english", "french", "german", "spanish")
ENTRY = re.compile(r'(?m)^\s*([A-Za-z_0-9][\w.\-\']*):\d*[ \t]*"(.*)"')
VANILLA_ONLY = ("GREAT_PRINCE", "GREAT_PRINCESS", "fortified_frontier_desc")


def catalogue(base, language):
    """key -> (file name, in replace/, text) of the definition read last."""
    found = {}
    files = base.rglob(f"*_l_{language}.yml")
    for path in sorted(files, key=lambda p: ("replace" in p.relative_to(base).parts[:-1], p.name)):
        replace = "replace" in path.relative_to(base).parts[:-1]
        for key, value in ENTRY.findall(path.read_text(encoding="utf-8-sig", errors="replace")):
            found[key] = (path.name, replace, value)
    return found


def losing(mod, vanilla, require_replace=False):
    out = []
    for key, (name, replace, value) in mod.items():
        if replace or key not in vanilla:
            continue
        their_name, their_replace, their_value = vanilla[key]
        if value != their_value and (require_replace or their_replace or name < their_name):
            out.append(f"{key}: move {name}'s override of vanilla {their_name} to replace/")
    return out


def main() -> int:
    mods = {language: catalogue(ROOT / "localisation", language) for language in LANGUAGES}
    failures = [f"{language}: {key} belongs to vanilla content; give the mod its own key"
                for language, mod in mods.items() for key in VANILLA_ONLY if key in mod]

    planted = {"k": ("a_l_english.yml", False, "mine")}
    if not losing(planted, {"k": ("b_l_english.yml", False, "theirs")}):
        failures.append("the check no longer sees a planted losing key")

    game = vanilla_root()
    if game is None:
        print("SKIP: precedence against vanilla needs an EU4 installation")
    else:
        for language, mod in mods.items():
            failures += [f"{language}: {line}" for line in losing(
                mod, catalogue(game / "localisation", language), require_replace=language == "english")]

    for failure in failures:
        print(f"FAIL: {failure}")
    if failures:
        return 1
    print("LOCALISATION VANILLA PRECEDENCE PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
