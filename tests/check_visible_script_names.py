"""What the player reads in a tooltip: no raw script names, no runaway lists.

EU4 builds tooltips from the script itself. A bare `has_country_flag = x` prints
"Have the country flag x" and `change_variable` prints "Change x by 1", with the
raw name unless a localisation key of the same name exists. A call to a
bookkeeping effect prints every line inside it.

This walks the blocks the player can hover (missions, decisions, visible event
options, reforms, government mechanics, estate privileges, disasters, great
projects, diplomatic actions and the other lists below), expands scripted
triggers and effects, skips what `hidden_trigger`, `hidden_effect` and
`custom_trigger_tooltip` hide, and fails on

* a flag or variable name with no localisation key in the mod or in vanilla;
* a block longer than MAX_LINES lines, unless it is listed in KNOWN_LARGE.

Not covered: scripted GUI buttons (their hover text is the `tooltip` key), files
and ids marked as tests, and how the engine actually wraps the lines.

Run from the mod root:  python tests/check_visible_script_names.py [--list]
"""
import re
import sys
from pathlib import Path

from clausewitz_testlib import ROOT, vanilla_localisation_keys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MAX_LINES = 120
# A reform's hover is a few lines; a lineage list belongs behind custom_trigger_tooltip.
# Religion stays at the top of both blocks here so that conversion removes the reform.
COPIED_GATE_ALLOWED = {"lit_confessional_guarantee_reform"}
# Requirement trees still to be summarised; remove an entry when it shrinks.
KNOWN_LARGE = {
    "wr_attempt_west_slavic_transition_decision",
    "wr_codify_west_ruthenian_group_decision",
}
# Variables printed by the mod's copies of vanilla files; vanilla shows them too.
VANILLA_PRINTS = {
    "ArmyTradtionOfFROM", "OpinionOfFROM", "PERSIAN_INFLUENCE_COST", "CAS_Development", "SPA_Development",
    "num_of_forced_conversions", "num_of_forced_culture_conversions", "persian_influence_elevation_counter",
    "sold_indulgences", "zoroastrian_invitation_charges",
}
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|#[^\n]*|<=|>=|!=|[{}=<>]|[^\s{}=<>#"!]+|!')
HIDDEN = {"hidden_trigger", "hidden_effect", "custom_trigger_tooltip", "ai_chance", "ai_will_do", "limit"}
FLAGS = {"has_country_flag", "has_province_flag", "has_global_flag", "has_ruler_flag", "has_heir_flag",
         "has_consort_flag"}
DATED_FLAGS = {"had_country_flag", "had_province_flag", "had_global_flag", "had_ruler_flag"}
VARIABLES = {"check_variable", "is_variable_equal", "set_variable", "change_variable", "subtract_variable",
             "multiply_variable", "divide_variable", "export_to_variable", "modulo_variable", "round_variable"}
TEST_MARK = re.compile(r"Test|_test|test_", re.I)


def parse(text):
    tokens = [t for t in TOKEN.findall(text) if not t.startswith("#")]
    position = 0

    def block():
        nonlocal position
        items = []
        while position < len(tokens):
            token = tokens[position]
            position += 1
            if token == "}":
                return items
            if token == "{":
                items.append((None, block()))
                continue
            if position < len(tokens) and tokens[position] in ("=", "<", ">", "<=", ">=", "!="):
                position += 1
                if position < len(tokens) and tokens[position] == "{":
                    position += 1
                    items.append((token.strip('"'), block()))
                else:
                    items.append((token.strip('"'), tokens[position].strip('"')))
                    position += 1
            else:
                items.append((None, token.strip('"')))
        return items

    return block()


def load(folder):
    for path in sorted((ROOT / folder).rglob("*.txt")):
        yield path.relative_to(ROOT).as_posix(), parse(path.read_text(encoding="cp1252", errors="replace"))


def definitions(folder):
    return {key: value for _, tree in load(folder) for key, value in tree if key and isinstance(value, list)}


def read_block(items, table, names, stack=()):
    """(lines the engine prints, raw names among them) for one hoverable block."""
    lines, raw = 0, []
    for key, value in items:
        if key is None or key in HIDDEN:
            continue
        if key == "custom_tooltip":
            lines += 1
        elif key in FLAGS or key in DATED_FLAGS or key in VARIABLES:
            lines += 1
            fields = dict((k, v) for k, v in value if k) if isinstance(value, list) else {}
            name = value if key in FLAGS else fields.get("flag" if key in DATED_FLAGS else "which")
            # $PARAM$ names are substituted before the engine prints them.
            if isinstance(name, str) and "$" not in name and name not in names:
                raw.append((key, name))
        elif key in table:
            if key not in stack:
                more, found = read_block(table[key], table, names, stack + (key,))
                lines, raw = lines + more, raw + found
        elif isinstance(value, list):
            more, found = read_block(value, table, names, stack)
            lines, raw = lines + more + (key != "AND"), raw + found
        else:
            lines += 1
    return lines, raw


def blocks(items, name):
    return [value for key, value in items if key == name and isinstance(value, list)]


def hoverable():
    """Yield (file, owner, slot, "trigger"|"effect", items)."""
    for rel, tree in load("missions"):
        for _, series in tree:
            if isinstance(series, list):
                for name, mission in series:
                    if name and isinstance(mission, list):
                        for slot in ("trigger", "effect"):
                            for body in blocks(mission, slot):
                                yield rel, name, slot, slot, body
    for rel, tree in load("decisions"):
        for _, group in tree:
            if isinstance(group, list):
                for name, decision in group:
                    if isinstance(decision, list):
                        for slot, kind in (("allow", "trigger"), ("effect", "effect")):
                            for body in blocks(decision, slot):
                                yield rel, name, slot, kind, body
    for rel, tree in load("events"):
        for kind, event in tree:
            if kind not in ("country_event", "province_event") or ("hidden", "yes") in event:
                continue
            ident = next((v for k, v in event if k == "id"), "?")
            for index, option in enumerate(blocks(event, "option")):
                body = [(k, v) for k, v in option if k not in ("name", "trigger", "highlight", "goto")]
                yield rel, f"{ident}#{index}", "option", "effect", body
    flat = (
        ("common/government_reforms", ("trigger",), ()),
        ("common/great_projects", ("build_trigger", "can_use_modifiers_trigger", "can_upgrade_trigger"), ()),
        ("common/estate_privileges", ("can_select", "is_valid"), ("on_granted", "on_revoked")),
        ("common/disasters", ("can_start", "can_stop"), ()),
        ("common/peace_treaties", ("is_allowed", "allow"), ("effect",)),
        ("common/parliament_issues", ("allow",), ("effect",)),
        ("common/church_aspects", ("trigger", "is_available"), ("effect",)),
        ("common/policies", ("allow",), ()),
        ("common/ruler_personalities", ("allow",), ()),
    )
    for folder, triggers, effects in flat:
        for rel, tree in load(folder):
            for name, body in tree:
                if isinstance(body, list):
                    for slots, kind in ((triggers, "trigger"), (effects, "effect")):
                        for slot in slots:
                            for block in blocks(body, slot):
                                yield rel, name, slot, kind, block

    def nested(items, owner, triggers, effects, rel):
        for key, value in items:
            if not isinstance(value, list):
                continue
            if key in triggers:
                yield rel, owner, key, "trigger", value
            elif key in effects:
                yield rel, owner, key, "effect", value
            else:
                label = next((v for k, v in value if k in ("name", "key") and isinstance(v, str)), None)
                yield from nested(value, label or key or owner, triggers, effects, rel)

    for folder, triggers, effects in (("common/government_mechanics", ("trigger",), ("effect",)),
                                      ("common/new_diplomatic_actions", ("allow",), ("on_accept", "on_decline"))):
        for rel, tree in load(folder):
            yield from nested(tree, "?", triggers, effects, rel)


def localisation_names():
    keys = set()
    for path in (ROOT / "localisation").rglob("*_l_english.yml"):
        keys.update(re.findall(r'(?m)^\s*([A-Za-z0-9_.\-]+):\d*\s*"', path.read_text(encoding="utf-8-sig")))
    return keys


def self_test():
    table = {
        "book_keeping": parse("set_variable = { which = tally value = 0 }"),
        "quiet": parse("hidden_effect = { set_variable = { which = tally value = 0 } }"),
    }
    cases = (
        ("bare flag", "has_country_flag = secret", 1),
        ("named flag", "has_country_flag = named", 0),
        ("dated flag", "had_country_flag = { flag = secret days = 5 }", 1),
        ("variable inside an if", "if = { limit = { has_country_flag = secret } change_variable = "
                                  "{ which = tally value = 1 } }", 1),
        ("variable behind a scripted effect", "book_keeping = yes", 1),
        ("hidden scripted effect", "quiet = yes", 0),
        ("hidden trigger", "hidden_trigger = { has_country_flag = secret }", 0),
        ("sentence over the flag", "custom_trigger_tooltip = { tooltip = x has_country_flag = secret }", 0),
        ("substituted parameter", "change_variable = { which = $PATH$ value = 1 }", 0),
    )
    for label, script, expected in cases:
        found = len(read_block(parse(script), table, {"named"})[1])
        assert found == expected, f"self-test {label!r}: expected {expected} raw names, found {found}"
    assert read_block(parse("add_prestige = 1\n" * 150), {}, set())[0] == 150
    assert read_block(parse("hidden_effect = { " + "add_prestige = 1\n" * 150 + "}"), {}, set())[0] == 0
    return len(cases) + 2


def copied_reform_gates():
    """Reforms whose trigger repeats potential word for word, which prints every condition twice."""
    found = []
    for rel, tree in load("common/government_reforms"):
        for name, body in tree:
            if not isinstance(body, list) or name in COPIED_GATE_ALLOWED:
                continue
            potential, trigger = blocks(body, "potential"), blocks(body, "trigger")
            if potential and trigger == potential and potential[0] != [("has_reform", name)]:
                found.append(f"{rel}: {name} copies potential into trigger; delete the trigger")
    return found


def main():
    planted = self_test()
    names = localisation_names() | VANILLA_PRINTS
    vanilla = vanilla_localisation_keys("english")
    if vanilla is not None:
        names |= vanilla
    triggers, effects = definitions("common/scripted_triggers"), definitions("common/scripted_effects")
    raw_problems, size_problems, still_large, count = [], [], set(), 0
    for rel, owner, slot, kind, items in hoverable():
        if TEST_MARK.search(rel) or TEST_MARK.search(str(owner)):
            continue
        count += 1
        lines, raw = read_block(items, triggers if kind == "trigger" else effects, names)
        raw_problems += [f"{rel}: {owner} ({slot}) prints the raw name {name!r} from {atom}" for atom, name in raw]
        if lines > MAX_LINES:
            still_large.add(owner)
            if owner not in KNOWN_LARGE:
                size_problems.append(f"{rel}: {owner} ({slot}) prints about {lines} lines (limit {MAX_LINES})")
    stale = KNOWN_LARGE - still_large
    problems = sorted(set(raw_problems)) + size_problems + copied_reform_gates()
    problems += [f"KNOWN_LARGE still lists {name}, which now fits: remove it" for name in sorted(stale)]
    if vanilla is None and raw_problems:
        print("SKIP raw names: without the installed game a name may be localised by vanilla;",
              len(set(raw_problems)), "unconfirmed")
        problems = [p for p in problems if "prints the raw name" not in p]
    if problems:
        print(f"VISIBLE SCRIPT CHECK FAIL: {len(problems)} problem(s)")
        for line in problems if "--list" in sys.argv else problems[:30]:
            print("  " + line)
        print("Fix: name the flag or variable in localisation, or wrap bookkeeping in hidden_effect / "
              "hidden_trigger, or summarise it with custom_tooltip / custom_trigger_tooltip.")
        return 1
    print(f"VISIBLE SCRIPT CHECK PASS: {count} hoverable blocks, no raw flag or variable names, none over "
          f"{MAX_LINES} lines apart from {len(KNOWN_LARGE)} listed; {planted} self-tests. Static only.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
