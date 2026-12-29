"""Conservative Clausewitz rewrites. Never execute text from a model or a report."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from difflib import unified_diff
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def audit_applied(root, directory):
    receipts = {}
    for log in sorted(directory.glob("code_*.log")):
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.fullmatch(r"applied (.+) [a-f0-9]{64} -> ([a-f0-9]{64})", line)
            if m:
                path = (root / m[1]).resolve()
                if path.is_relative_to(root) and path.suffix == ".txt":
                    receipts[path] = m[2], log.name
    for path, (expected, log) in receipts.items():
        same = path.is_file() and digest(path.read_bytes()) == expected
        print(f"{'confirmed' if same else 'changed'}: {path.relative_to(root).as_posix()} ({log})")
    return len(receipts)


# Only bare, positive predicates. No quoted strings, macros, comments or effects.
SINGLE = re.compile(
    r"(?m)^([ \t]+)OR = \{\n\1\t(has_reform = \w+)\n\1\}(?=\n|$)")
FLAT = re.compile(
    r"(?m)^([ \t]+)OR = \{\n((?:\1\thas_reform = \w+\n)*)"
    r"\1\tOR = \{ (has_reform = \w+(?: has_reform = \w+)+) \}\n"
    r"((?:\1\thas_reform = \w+\n)*)\1\}(?=\n|$)")
PACT = re.compile(
    r"(?m)^([ \t]+)OR = \{\n\1\tOR = \{ ((?:alliance_with = [A-Z]{3} )+)\}\n"
    r"\1\t(\w+) = yes\n\1\}(?=\n|$)")
PERMANENT_CLAIM = "rip_add_permanent_claim_to_root_if_unowned_and_uncored"
CLAIM_BODY = ("if = { limit = { NOT = { owned_by = ROOT } NOT = { is_core = ROOT } } "
              "add_permanent_claim = ROOT }")
CLAIM_PROVINCES = (284, 2413, 2414, 287)
CLAIM_TOKENS = r"\s+".join(map(re.escape, CLAIM_BODY.split()))
CLAIM_GROUP = re.compile(
    r"(?m)^(?P<indent>[ \t]+)"
    + r"\n(?P=indent)".join(rf"{province} = \{{\s+{CLAIM_TOKENS}\s+\}}"
                             for province in CLAIM_PROVINCES)
    + r"(?=\n|$)")


def claim_group(text, locations):
    for match in CLAIM_GROUP.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        if locations.intersection(range(line, line + match[0].count("\n") + 1)):
            after = "\n".join(f"{match[1]}{province} = {{ {PERMANENT_CLAIM} = yes }}"
                              for province in CLAIM_PROVINCES)
            yield dict(rule="shared-permanent-claim-effect", line=line, start=match.start(),
                       before=match[0], after=after)


def pact_guards(text: str) -> dict[str, set[str]]:
    """Only accept direct siblings of the outer OR, never a nested AND or NOT."""
    result = {}
    for match in re.finditer(r"(?m)^(\w+) = \{\n\tOR = \{\n"
                             r"((?:\t\talliance_with = [A-Z]{3}\n)+)", text):
        if len(re.findall(rf"(?m)^{match[1]} = \{{", text)) == 1:
            result[match[1]] = set(re.findall(r"alliance_with = ([A-Z]{3})", match[2]))
    return result


def trigger_bodies(root):
    """Index complete unparameterised predicates. Ignore ambiguous definitions."""
    bodies = defaultdict(list)
    counts = defaultdict(int)
    for path in sorted((root / "common/scripted_triggers").glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig")
        for name in re.findall(r"(?m)^(\w+)\s*=\s*\{", text):
            counts[name] += 1
        for m in re.finditer(r"(?m)^(\w+) = \{\n((?:[ \t]+[\w \t.={}-]+\n)+)^\}$", text):
            body = " ".join(m[2].split())
            if body.count("=") >= 4 and body.count("{") == body.count("}"):
                bodies[body].append(m[1])
    return {body: names[0] for body, names in bodies.items()
            if len(names) == 1 and counts[names[0]] == 1}


def reported_lines(cache):
    """Use findings as locations only. No model-generated code ever enters the patch."""
    locations = defaultdict(set)
    for key, results in cache.execute("SELECT key, findings FROM chunks"):
        _, source_hash, path, first, length = json.loads(key)
        if path.startswith(("decisions/", "events/")) or path == "missions/Zaporozhie_Missions.txt":
            for item in json.loads(results):
                line = item.get("line")
                if type(line) is int and first <= line < first + length:
                    locations[path, source_hash].add(line)
    return locations


def shared_filters(text, locations, bodies):
    """Match a province test in allow and the exact same limit in the random selection."""
    if not locations:
        return []
    edits = []
    for m in re.finditer(r"(?m)^[ \t]+allow = \{ [^#\n\"]*?any_owned_province = \{ "
                         r"(?P<body>[\w .={}-]+) \} \}\n"
                         r"[ \t]+effect = \{\n(?:[ \t]+\w+ = [-\w. =]+\n)*"
                         r"[ \t]+random_owned_province = \{\n[ \t]+limit = \{ (?P=body) \}$", text):
        line = text.count("\n", 0, m.start()) + 1
        if not {line, line + m[0].count("\n")} & locations:
            continue
        helper = bodies.get(m["body"])
        if helper and m[0].count(m["body"]) == 2:
            edits.append(dict(rule="shared-province-filter", line=line, start=m.start(), before=m[0],
                              after=m[0].replace(m["body"], helper + " = yes")))
    return edits


def event_filters(text, locations, bodies):
    """Reuse a known trigger for repeated province predicates flagged by a reviewer."""
    found = defaultdict(list)
    for m in re.finditer(r"(?m)^(?:[ \t]+every_owned_province = \{\n[ \t]+limit = \{\n"
                         r"|[ \t]+num_of_owned_provinces_with = \{\n[ \t]+value = \d+\n)"
                         r"(?P<body>(?:[ \t]+[\w \t.={}-]+\n)+?)^[ \t]+\}$", text):
        helper = bodies.get(" ".join(m["body"].split()))
        if helper:
            found[helper].append(m)
    edits = []
    for helper, matches in found.items():
        if len(matches) < 2:
            continue
        group = []
        flagged = False
        for m in matches:
            body = m["body"]
            start = m.start("body")
            line = text.count("\n", 0, start) + 1
            flagged |= bool(locations.intersection(range(line, line + body.count("\n"))))
            indent = body[:len(body) - len(body.lstrip())]
            group.append(dict(rule="repeated-province-filter", line=line, start=start, before=body,
                              after=f"{indent}{helper} = yes\n"))
        if flagged:
            edits.extend(group)
    return edits


def propose(path: str, text: str, guards: dict[str, set[str]]) -> list[dict]:
    edits = []

    def add(match, rule, replacement):
        # A multiline quoted description can contain literal Clausewitz examples.
        prefix = text[:match.start()]
        if re.sub(r'"(?:[^"\\]|\\.)*"|#[^\n]*', '', prefix).count('"'):
            return
        edits.append(dict(rule=rule, line=text.count("\n", 0, match.start()) + 1,
                          start=match.start(), before=match[0], after=replacement))

    if path.startswith(("common/scripted_triggers/", "common/government_mechanics/")):
        for m in SINGLE.finditer(text):
            add(m, "single-reform", m[1] + m[2])
        for m in FLAT.finditer(text):
            inner = "".join(m[1] + "\t" + condition + "\n"
                            for condition in re.findall(r"has_reform = \w+", m[3]))
            add(m, "flat-reforms", m[1] + "OR = {\n" + m[2] + inner + m[4] + m[1] + "}")
    if path.startswith("missions/"):
        for m in PACT.finditer(text):
            tags = set(re.findall(r"alliance_with = ([A-Z]{3})", m[2]))
            if tags <= guards.get(m[3], set()):
                add(m, "duplicate-allies", f"{m[1]}{m[3]} = yes")
    return edits


def rewrite(text: str, edits: list[dict]) -> str:
    stop = len(text)
    for edit in sorted(edits, key=lambda e: e["start"], reverse=True):
        start = edit["start"]
        end = start + len(edit["before"])
        if end > stop or text[start:end] != edit["before"]:
            raise ValueError("Застарілі або накладені правки")
        text = text[:start] + edit["after"] + text[end:]
        stop = start
    return text


def replace_checked(path: Path, original: bytes, data: bytes):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        if path.is_symlink() or path.read_bytes() != original:
            raise ValueError(f"Файл змінено під час перевірки: {path}")
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def run(root, directory, cache, files, approvals):
    """A plan is evidence only. Re-derive approved edits from live sources before writing."""
    cache.execute("CREATE TABLE IF NOT EXISTS code_checks "
                  "(key TEXT PRIMARY KEY, proposals TEXT NOT NULL)")
    definitions = root / "common/scripted_triggers/zaz_het_triggers.txt"
    dependencies = definitions.read_bytes()
    claim_file = root / "common/scripted_effects/rip_claim_effects.txt"
    claim_source = claim_file.read_bytes() if claim_file.is_file() else b""
    claim_text = claim_source.decode("utf-8").replace("\r\n", "\n")
    claim_definitions = re.findall(rf"(?m)^{PERMANENT_CLAIM} = \{{\n([\s\S]*?)^\}}", claim_text)
    can_reuse_claim = (len(claim_definitions) == 1
                      and " ".join(claim_definitions[0].split()) == CLAIM_BODY)
    guards = pact_guards(dependencies.decode("utf-8").replace("\r\n", "\n"))
    bodies = trigger_bodies(root)
    locations = reported_lines(cache)
    overrides = json.loads((root / "tools/data/vanilla_overrides_manifest.json").read_text(
        encoding="utf-8"))["overrides"]
    protected = {o["path"] for o in overrides}
    version = digest(Path(__file__).read_bytes() + dependencies)
    trigger_hash = digest(json.dumps(bodies, sort_keys=True).encode())
    entries = {}
    sources = {}
    scanned = reused = 0
    for file in files:
        relative = file.relative_to(root).as_posix()
        decision = relative.startswith(("decisions/", "events/"))
        if (file.suffix != ".txt" or relative in protected or not relative.startswith(
                ("missions/", "common/scripted_triggers/", "common/government_mechanics/", "decisions/", "events/"))):
            continue
        raw = file.read_bytes()
        if (raw.startswith(b"\xef\xbb\xbf") or b"generated" in raw[:512].lower()
                or b"\r" in raw.replace(b"\r\n", b"") or b"\r\n" in raw and b"\n" in raw.replace(b"\r\n", b"")):
            continue
        try:
            text = raw.decode("utf-8").replace("\r\n", "\n")
        except UnicodeDecodeError:
            continue
        scanned += 1
        source_hash = digest(raw)
        flagged = sorted(locations[relative, source_hash])
        claim_mission = relative == "missions/Zaporozhie_Missions.txt"
        helper_hash = trigger_hash if decision else digest(claim_source) if claim_mission else None
        key = json.dumps([version, relative, source_hash, flagged, helper_hash])
        cached = cache.execute("SELECT proposals FROM code_checks WHERE key = ?", (key,)).fetchone()
        if cached and not approvals:
            edits = json.loads(cached[0])
            reused += 1
        else:
            edits = propose(relative, text, guards)
            if claim_mission and can_reuse_claim and flagged:
                edits.extend(claim_group(text, set(flagged)))
            if decision and flagged:
                match_filters = event_filters if relative.startswith("events/") else shared_filters
                edits.extend(match_filters(text, set(flagged), bodies))
            cache.execute("INSERT OR REPLACE INTO code_checks VALUES (?,?)", (key, json.dumps(edits)))
            if scanned % 40 == 0:
                cache.commit()
        for edit in edits:
            token = digest((key + json.dumps(edit, sort_keys=True)).encode())[:16]
            entries[token] = relative, edit
            sources[relative] = raw, text
    cache.commit()
    print(f"Правила для реформ, союзів і провінцій: {scanned} файлів, з кешу {reused}, пропозицій {len(entries)}.")
    selected = set(approvals or entries)
    if selected - entries.keys():
        raise ValueError("Невідомі або застарілі ID, жодних змін: " + ", ".join(sorted(selected - entries.keys())))
    if not selected:
        return 0
    by_file = defaultdict(list)
    log = []
    for token, (relative, edit) in entries.items():
        if token in selected:
            by_file[relative].append(edit)
            log.append(f"{token} {relative}:{edit['line']} {edit['rule']}")
    changes = {}
    diff = []
    for relative, edits in by_file.items():
        raw, text = sources[relative]
        updated = rewrite(text, edits)
        diff.extend(unified_diff(text.splitlines(True), updated.splitlines(True),
                                 fromfile="a/" + relative, tofile="b/" + relative))
        changes[relative] = (updated.replace("\n", "\r\n") if b"\r\n" in raw else updated).encode()
    report = directory / f"code_{datetime.now():%Y%m%d_%H%M%S_%f}"
    report.with_suffix(".diff").write_text("".join(diff), encoding="utf-8", newline="\n")
    print("\n".join(log))
    print(report.with_suffix(".diff"))
    with report.with_suffix(".log").open("x", encoding="utf-8") as out:
        out.write("\n".join(log) + "\n")
        if approvals:
            if definitions.read_bytes() != dependencies or trigger_bodies(root) != bodies:
                raise ValueError("Змінено визначення тригерів")
            if any(relative == "missions/Zaporozhie_Missions.txt" and edit["rule"] == "shared-permanent-claim-effect"
                   for relative, edits in by_file.items() for edit in edits) and claim_file.read_bytes() != claim_source:
                raise ValueError("Змінено визначення ефекту претензій")
            for relative, data in changes.items():
                raw, _ = sources[relative]
                path = root / relative
                if path.resolve() != path:
                    raise ValueError(f"Змінено шлях: {relative}")
                replace_checked(path, raw, data)
                out.write(f"applied {relative} {digest(raw)} -> {digest(data)}\n")
                out.flush()
                os.fsync(out.fileno())
            print(f"Застосовано правок коду: {len(selected)}, файлів: {len(changes)}.")
    return 0
