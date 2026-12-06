"""No event or opinion under else_if / else in a scripted effect.

Measured in EU4 1.37.5 (diagnostics/engine_probes_20260929/analysis/q3_table_runG_scripted_effect_all_kinds.txt):
in an `else_if` or `else` body of a scripted effect `country_event` (probed with days = 1) and every form of
`add_opinion` are dropped without a word in error.log, also in a nested `if`, in hidden_effect and through a
called scripted effect. Flags and modifiers in the same body still happen, so the state moves on and the event
that should resolve it never comes. Write separate `if`s with an explicit NOT instead.

An event without `days` was not probed; it is banned too, so nobody has to know which kind is safe. The one
exception is the vanilla Kalmar line, copied verbatim into the mod's override of the on_action effects.

Planted: a direct event, an opinion in a nested if, a call chain, and a legal separate `if`.
"""
from __future__ import annotations

import re
import sys

from clausewitz_testlib import ROOT, _mask_comments_and_strings, matching_brace

EFFECTS = ROOT / "common/scripted_effects"
LOSSY = ("country_event", "province_event", "add_opinion", "reverse_add_opinion")
VANILLA_VERBATIM = {("01_scripted_effects_for_on_actions.txt", "on_new_monarch_effect", "country_event")}
BLOCK = re.compile(r"([\w.:-]+)\s*=\s*\{")
CALL = re.compile(r"(?<![\w.:-])([\w.:-]+)\s*=\s*(\{|yes\b)")


def definitions(code: str):
    """(name, body) of every top-level block of one masked file."""
    position = 0
    while match := BLOCK.search(code, position):
        end = matching_brace(code, match.end() - 1)
        yield match[1], code[match.end():end]
        position = end + 1


def else_bodies(body: str):
    for match in re.finditer(r"(?<![\w.:-])else(?:_if)?\s*=\s*\{", body):
        yield match.end(), body[match.end():matching_brace(body, match.end() - 1)]


def problems(files: dict[str, str]) -> list[tuple[str, str, str]]:
    """files: name -> script text. Returns (file, effect, offending key)."""
    effects = {name: (file, body) for file, text in files.items()
               for name, body in definitions(_mask_comments_and_strings(text))}
    calls = {name: {m[1] for m in CALL.finditer(body)} for name, (_, body) in effects.items()}
    lossy = set(LOSSY)
    while True:
        more = {name for name, used in calls.items() if name not in lossy and used & lossy}
        if not more:
            break
        lossy |= more
    found = []
    for name, (file, body) in effects.items():
        for _, branch in else_bodies(body):
            for match in CALL.finditer(branch):
                if match[1] in lossy and (file, name, match[1]) not in found:
                    found.append((file, name, match[1]))
    return found


def main() -> int:
    direct = {"a.txt": "x = { if = { limit = { a = yes } } else = { country_event = { id = a.1 days = 1 } } }"}
    nested = {"a.txt": "x = { else_if = { limit = { a = yes } if = { limit = { b = yes } add_opinion = { who = FRA } } } }"}
    chain = {"a.txt": "x = { else = { y = yes } } y = { hidden_effect = { z = yes } }",
             "b.txt": "z = { reverse_add_opinion = { who = FRA } }"}
    legal = {"a.txt": "x = { if = { country_event = { id = a.1 } } else = { set_country_flag = f # country_event = {\n } }"}
    assert problems(direct) == [("a.txt", "x", "country_event")]
    assert problems(nested) == [("a.txt", "x", "add_opinion")]
    assert problems(chain) == [("a.txt", "x", "y")]
    assert problems(legal) == []

    files = {path.name: path.read_text(encoding="utf-8-sig") for path in sorted(EFFECTS.glob("*.txt"))}
    found = [item for item in problems(files) if item not in VANILLA_VERBATIM]
    for file, effect, key in found:
        print(f"FAIL common/scripted_effects/{file}: {effect}: `{key}` under else/else_if is dropped by the engine")
    if found:
        return 1
    print(f"ELSE BRANCH EFFECTS PASS: {len(files)} files; no event or opinion under else/else_if "
          "(static; the vanilla Kalmar line is left as vanilla has it)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
