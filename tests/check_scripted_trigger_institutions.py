#!/usr/bin/env python3
"""has_institution must not reach missions, events or decisions through a scripted trigger.

EU4 1.37.5 logs `failed trigger validation for "has_institution"` when such a trigger is
instantiated there, and the institution test is lost (28 entries in the UZH and ZAZ runs).
Write the condition at the call site instead. Static only.
"""
import re
import sys

from clausewitz_testlib import ROOT

CALLERS = ("missions", "events", "decisions")


def code(path):
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="cp1252", errors="replace"))


def definitions():
    found = {}
    for path in sorted((ROOT / "common/scripted_triggers").glob("*.txt")):
        text = code(path)
        for match in re.finditer(r"(?m)^(\w+)\s*=\s*\{", text):
            depth, index = 1, match.end()
            while depth:
                depth += (text[index] == "{") - (text[index] == "}")
                index += 1
            found[match.group(1)] = text[match.end():index - 1]
    return found


def carriers(bodies):
    """Names whose body tests an institution, directly or through another scripted trigger."""
    tainted = {name for name, body in bodies.items() if re.search(r"\bhas_institution\s*=", body)}
    while True:
        more = {name for name, body in bodies.items() if name not in tainted
                and set(re.findall(r"\b(\w+)\s*=\s*(?:yes|no)\b", body)) & tainted}
        if not more:
            return tainted
        tainted |= more


def main():
    planted = {"a": "has_institution = x", "b": "a = yes", "c": "is_year = 1500"}
    assert carriers(planted) == {"a", "b"}, "self-test"
    tainted = carriers(definitions())
    problems = []
    for folder in CALLERS:
        for path in sorted((ROOT / folder).rglob("*.txt")):
            for name in sorted(set(re.findall(r"\b(\w+)\s*=\s*(?:yes|no)\b", code(path))) & tainted):
                problems.append(f"{path.relative_to(ROOT).as_posix()}: {name}")
    if problems:
        print("SCRIPTED TRIGGER INSTITUTION CHECK FAIL:")
        print("\n".join("  " + line for line in problems))
        return 1
    print(f"SCRIPTED TRIGGER INSTITUTION CHECK PASS: {len(tainted)} triggers test an institution, "
          "none is called from missions, events or decisions. Static only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
