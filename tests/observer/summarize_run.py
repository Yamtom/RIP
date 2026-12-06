#!/usr/bin/env python3
"""Summarise EU4 observer runs into report-ready tables.

The observer harness (``run_observer.ps1``) leaves 60+ MB text saves and raw
logs behind. This script reads them once, in a streaming pass, and writes a
compact Markdown/JSON summary, so nobody (human or model) has to open a save.

Usage, from the mod root::

    python -B tests/observer/summarize_run.py diagnostics/observer_runs/<batch>
    python -B tests/observer/summarize_run.py <batch> --baseline clean_error.log
    python -B tests/observer/summarize_run.py one.eu4 two.eu4 --tags KIE,MOS
    python -B tests/observer/summarize_run.py --self-test

A batch directory holds ``run_NN/`` folders; each holds ``manifest.json``,
``checkpoint_<year>.eu4`` and ``logs/error.log``. A batch writes
``summary.md`` and ``summary.json`` next to the runs. Plain ``.eu4`` paths are
summarised as one pseudo-run and print to stdout.

What it measures, per tag and checkpoint: provinces, development, subjects,
active wars and claims on foreign land. It also lists subject casus belli
(duration, missing ``end_date``, several at once) and groups ``error.log`` into
signatures, optionally against a clean baseline log.

What it cannot see: a save is a snapshot. A casus belli or claim that appeared
and expired between two checkpoints is invisible, flags keep only their latest
date, and repeated events leave no counter. Treat the tables as evidence for
what existed on each date, not as proof that nothing else happened.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

DEFAULT_TAGS = (
    "KIE", "KRU", "MOS", "RUS", "ZAZ", "HET", "HLC",
    "VLN", "CHR", "UZH", "PLT", "POL", "LIT", "PLC",
)

# Mirror of SUBJECT_CBS in tests/check_subject_cb_limits.py (months). The generic
# cb_force_tributary has cap 0 there (no effect may grant it); in a save it can
# come from vanilla, so here it is listed but never judged.
SUBJECT_CB_CAPS = {
    "cb_restore_personal_union": 240,
    "cb_vassalize_mission": 120,
    "cb_force_tributary_mission": 120,
    "cb_force_tributary": 0,
}
# Vanilla personal-union grants RIP carries over unchanged (Austrian missions
# give 300 months, the vanilla mission-reward effect gives none).
VANILLA_PU_TARGETS = {"BOH", "HUN", "POL", "PLC"}
VANILLA_PU_MONTHS = 300

CLAIM_SPIKE = 60   # new foreign claims between two checkpoints worth a look
CLAIM_LIMIT = 120  # BALANCE_PLAYTEST_REPORT: a full regional route is ~50-120

DATE_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
LOG_RECORD_RE = re.compile(r"^\[([\w.]+):\d+\]:\s*(.*)$")
LOG_DATE_RE = re.compile(r"\b\d{1,4}\.\d{1,2}\.\d{1,2}\b")
LOG_NEAR_LINE_RE = re.compile(r"near line: \d+")
CHECKPOINT_RE = re.compile(r"checkpoint_(\d{4})\.eu4$", re.I)


# --------------------------------------------------------------------------
# Save parsing
# --------------------------------------------------------------------------

def parse_date(text: str | None):
    match = DATE_RE.match(text or "")
    return tuple(int(part) for part in match.groups()) if match else None


def months_between(start: str | None, end: str | None) -> float | None:
    a, b = parse_date(start), parse_date(end)
    if not a or not b:
        return None
    return (b[0] - a[0]) * 12 + (b[1] - a[1]) + (b[2] - a[2]) / 30.0


def parse_save(path: str, wanted: tuple[str, ...]) -> dict:
    """One streaming pass over an EU4 text save.

    Brace depth, not indentation, decides what a line belongs to: province
    headers sit in column 0 while their bodies are indented.
    """
    wanted_set = set(wanted)
    out: dict = {
        "path": str(path), "date": None, "seed": None, "player": None,
        "owned": {},            # owner -> [province count, development]
        "countries": {},        # tag -> {raw_development, government_name, capital}
        "claims": {},           # wanted tag -> {"foreign": [...], "own": n, "permanent": [...]}
        "dependencies": [], "subject_cbs": [], "wars": [],
        "global_flags": {}, "country_flags": {},
    }
    owned = out["owned"]
    claims = out["claims"]
    section = None      # provinces | countries | diplomacy | war | gflags | skip
    depth = 0
    # province state
    pid = owner = None
    dev = 0.0
    capture = None
    pending = {"claims": [], "permanent_claims": []}
    # country state
    tag = None
    cur: dict = {}
    in_flags = False
    # diplomacy state
    dkind = None
    ddata: dict | None = None
    # war state
    war: dict | None = None

    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for raw in handle:
            s = raw.strip()
            if not s:
                continue
            braced = "{" in s or "}" in s

            if depth == 0:
                if s.endswith("={"):
                    name = s[:-2]
                    if name in ("provinces", "countries", "diplomacy"):
                        section = name
                    elif name in ("active_war", "previous_war"):
                        section = "war"
                        war = {"kind": name, "name": None, "attackers": set(),
                               "defenders": set(), "cb": None}
                    elif name == "flags":
                        section = "gflags"
                    else:
                        section = "skip"
                    depth = 1
                elif s.startswith("date=") and out["date"] is None:
                    out["date"] = s[5:].strip('"')
                elif s.startswith("multiplayer_random_seed="):
                    out["seed"] = s.split("=", 1)[1]
                elif s.startswith("player="):
                    out["player"] = s.split("=", 1)[1].strip('"')
                continue

            if section == "skip":
                if braced:
                    depth += s.count("{") - s.count("}")
                    if depth == 0:
                        section = None
                continue

            if section == "provinces":
                if depth == 1:
                    if s.endswith("={"):
                        pid = s[:-2]
                        owner = None
                        dev = 0.0
                        pending = {"claims": [], "permanent_claims": []}
                        capture = None
                elif depth == 2:
                    if s.startswith('owner="'):
                        owner = s[7:-1]
                    elif s.startswith("base_tax="):
                        dev += float(s[9:])
                    elif s.startswith("base_production="):
                        dev += float(s[16:])
                    elif s.startswith("base_manpower="):
                        dev += float(s[14:])
                    elif s.startswith("claims={") or s.startswith("permanent_claims={"):
                        key = "claims" if s.startswith("claims={") else "permanent_claims"
                        inner = s.split("{", 1)[1]
                        pending[key].extend(t.strip('"') for t in inner.replace("}", " ").split())
                        capture = key if s.count("{") > s.count("}") else None
                elif depth == 3 and capture and not braced:
                    pending[capture].extend(t.strip('"') for t in s.split())
                if braced:
                    depth += s.count("{") - s.count("}")
                    if depth < 3:
                        capture = None
                    if depth == 1 and pid is not None:
                        if owner:
                            row = owned.setdefault(owner, [0, 0.0])
                            row[0] += 1
                            row[1] += dev
                        for key, short in (("claims", "foreign"), ("permanent_claims", "permanent")):
                            for claimant in pending[key]:
                                if claimant not in wanted_set:
                                    continue
                                entry = claims.setdefault(
                                    claimant, {"foreign": [], "own": 0, "permanent": []})
                                if claimant == owner:
                                    entry["own"] += 1
                                elif key == "claims":
                                    entry["foreign"].append(pid)
                                else:
                                    entry["permanent"].append(pid)
                        pid = None
                    if depth == 0:
                        section = None
                continue

            if section == "countries":
                if depth == 1:
                    if s.endswith("={"):
                        tag = s[:-2].strip('"')
                        cur = {}
                        in_flags = False
                elif depth == 2:
                    if s.startswith("raw_development="):
                        cur["raw_development"] = float(s[16:])
                    elif s.startswith("government_name="):
                        cur["government_name"] = s[16:].strip('"')
                    elif s.startswith("capital="):
                        cur["capital"] = s[8:]
                    elif s.startswith("flags={") and tag in wanted_set:
                        in_flags = s.count("{") > s.count("}")
                elif depth == 3 and in_flags and "=" in s:
                    key, value = s.split("=", 1)
                    out["country_flags"].setdefault(tag, {})[key] = value
                if braced:
                    depth += s.count("{") - s.count("}")
                    if depth < 3:
                        in_flags = False
                    if depth == 1 and tag is not None:
                        out["countries"][tag] = cur
                        tag = None
                    if depth == 0:
                        section = None
                continue

            if section == "diplomacy":
                if depth == 1 and s.endswith("={"):
                    dkind = s[:-2]
                    ddata = {} if dkind in ("casus_belli", "dependency") else None
                elif depth == 2 and ddata is not None and "=" in s and not s.endswith("{"):
                    key, value = s.split("=", 1)
                    ddata[key] = value.strip('"')
                if braced:
                    depth += s.count("{") - s.count("}")
                    if depth == 1 and ddata:
                        if dkind == "dependency":
                            out["dependencies"].append(ddata)
                        elif ddata.get("type") in SUBJECT_CB_CAPS:
                            out["subject_cbs"].append(ddata)
                    if depth == 1:
                        ddata = None
                    if depth == 0:
                        section = None
                continue

            if section == "war":
                if s.startswith("add_attacker="):
                    war["attackers"].add(s[13:].strip('"'))
                elif s.startswith("add_defender="):
                    war["defenders"].add(s[13:].strip('"'))
                elif s.startswith("rem_attacker="):
                    war["attackers"].discard(s[13:].strip('"'))
                elif s.startswith("rem_defender="):
                    war["defenders"].discard(s[13:].strip('"'))
                elif s.startswith("casus_belli=") and war["cb"] is None:
                    war["cb"] = s[12:].strip('"')
                elif depth == 1 and s.startswith("name="):
                    war["name"] = s[5:].strip('"')
                if braced:
                    depth += s.count("{") - s.count("}")
                    if depth == 0:
                        war["attackers"] = sorted(war["attackers"])
                        war["defenders"] = sorted(war["defenders"])
                        out["wars"].append(war)
                        war = None
                        section = None
                continue

            if section == "gflags":
                if depth == 1 and "=" in s and not s.endswith("{"):
                    key, value = s.split("=", 1)
                    out["global_flags"][key] = value
                if braced:
                    depth += s.count("{") - s.count("}")
                    if depth == 0:
                        section = None
                continue

    return out


def parse_save_task(args):
    path, wanted = args
    try:
        return parse_save(path, wanted)
    except Exception as error:  # keep the batch going; report the broken save
        return {"path": str(path), "error": f"{type(error).__name__}: {error}"}


# --------------------------------------------------------------------------
# Per-tag metrics
# --------------------------------------------------------------------------

def tag_metrics(save: dict, tag: str) -> dict:
    count, dev = save["owned"].get(tag, [0, 0.0])
    subjects = [d for d in save["dependencies"] if d.get("first") == tag]
    overlords = [d for d in save["dependencies"] if d.get("second") == tag]
    subject_dev = sum(save["owned"].get(d.get("second"), [0, 0.0])[1] for d in subjects)
    wars = [w for w in save["wars"]
            if w["kind"] == "active_war" and (tag in w["attackers"] or tag in w["defenders"])]
    claim = save["claims"].get(tag, {"foreign": [], "own": 0, "permanent": []})
    notes = []
    if count:
        for d in overlords:
            notes.append(f"у підданстві {d.get('first')} ({d.get('subject_type')})")
        sub_cb_wars = [w for w in wars if w["cb"] in SUBJECT_CB_CAPS and tag in w["attackers"]]
        if sub_cb_wars:
            notes.append(f"війн за приводом на васала: {len(sub_cb_wars)}")
    return {
        "exists": count > 0,
        "provinces": count,
        "development": round(dev, 1),
        "subjects": len(subjects),
        "subject_types": dict(Counter(d.get("subject_type") for d in subjects)),
        "subject_development": round(subject_dev, 1),
        "wars": len(wars),
        "claims_foreign": len(claim["foreign"]),
        "claims_permanent": len(claim["permanent"]),
        "claims_foreign_ids": claim["foreign"],
        "claims_permanent_ids": claim["permanent"],
        "government": save["countries"].get(tag, {}).get("government_name"),
        "capital": save["countries"].get(tag, {}).get("capital"),
        "notes": notes,
    }


def audit_subject_cbs(save: dict, tags: tuple[str, ...] | None = None) -> list[dict]:
    """Judge subject CBs held by ``tags`` against the repo's duration caps.

    Other holders are listed but never judged: vanilla history hands out
    long personal-union CBs at the 1444 start (Bavarian lands, 100 years) that
    RIP neither wrote nor can cap. ``tags=None`` judges everyone.
    """
    judged = None if tags is None else set(tags)
    per_holder = Counter(cb.get("first") for cb in save["subject_cbs"]
                         if cb.get("type") != "cb_force_tributary"
                         and (judged is None or cb.get("first") in judged))
    rows = []
    for cb in save["subject_cbs"]:
        cb_type = cb.get("type")
        if judged is not None and cb.get("first") not in judged:
            rows.append({
                "holder": cb.get("first"), "type": cb_type, "target": cb.get("second"),
                "start": cb.get("start_date"), "end": cb.get("end_date"),
                "months": None, "vanilla_exception": False,
                "verdict": "поза списком тегів, не оцінюється", "failed": False,
                "judged": False,
            })
            continue
        target = cb.get("second")
        months = months_between(cb.get("start_date"), cb.get("end_date"))
        cap = SUBJECT_CB_CAPS.get(cb_type, 0)
        vanilla = cb_type == "cb_restore_personal_union" and target in VANILLA_PU_TARGETS
        problems = []
        if cb_type == "cb_force_tributary":
            verdict_note = "загальний, не оцінюється"
        else:
            verdict_note = ""
            if not cb.get("end_date"):
                if not vanilla:
                    problems.append("без end_date")
            elif months is not None:
                limit = VANILLA_PU_MONTHS if vanilla else cap
                if cap and months > limit + 1:
                    problems.append(f"понад межу {limit} міс.")
            if per_holder[cb.get("first")] > 1:
                problems.append(f"одночасно {per_holder[cb.get('first')]}")
        rows.append({
            "holder": cb.get("first"), "type": cb_type, "target": target,
            "start": cb.get("start_date"), "end": cb.get("end_date"),
            "months": None if months is None else round(months),
            "vanilla_exception": vanilla,
            "verdict": "; ".join(problems) if problems else (verdict_note or "ок"),
            "failed": bool(problems),
            "judged": True,
        })
    return rows


# --------------------------------------------------------------------------
# error.log
# --------------------------------------------------------------------------

def parse_error_log(path: Path) -> dict:
    counts: Counter = Counter()
    records = 0
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            match = LOG_RECORD_RE.match(line.strip())
            if not match:
                continue
            records += 1
            message = LOG_DATE_RE.sub("DATE", re.sub(r"\s+", " ", match.group(2)))
            message = LOG_NEAR_LINE_RE.sub("near line: N", message)
            counts[f"{match.group(1)}: {message}"] += 1
    return {"records": records, "signatures": dict(counts)}


# --------------------------------------------------------------------------
# Discovery
# --------------------------------------------------------------------------

def checkpoint_label(path: Path) -> str:
    match = CHECKPOINT_RE.search(path.name)
    return match.group(1) if match else path.stem


def read_manifest(run_dir: Path) -> dict:
    manifest = run_dir / "manifest.json"
    if not manifest.is_file():
        return {}
    try:
        return json.loads(manifest.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}


def discover(paths: list[str]) -> list[dict]:
    runs: list[dict] = []
    files = [Path(p) for p in paths if Path(p).is_file()]
    dirs = [Path(p) for p in paths if Path(p).is_dir()]
    if files:
        runs.append({"name": "—", "dir": None, "manifest": {},
                     "saves": sorted(files, key=checkpoint_label), "log": None})
    for directory in dirs:
        run_dirs = sorted(d for d in directory.glob("run_*") if d.is_dir())
        if not run_dirs:
            run_dirs = [directory]
        for run_dir in run_dirs:
            saves = sorted(run_dir.glob("checkpoint_*.eu4"), key=checkpoint_label)
            log = run_dir / "logs" / "error.log"
            runs.append({
                "name": run_dir.name.replace("run_", "") if run_dir != directory else directory.name,
                "dir": run_dir, "manifest": read_manifest(run_dir),
                "saves": saves, "log": log if log.is_file() else None,
            })
    return runs


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def md_table(headers: list[str], rows: list[list]) -> str:
    if not rows:
        return "_(порожньо)_\n"
    def cell(value):
        text = "—" if value is None or value == "" else str(value)
        return text.replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def yes_no(value: bool) -> str:
    return "так" if value else "ні"


def build(runs: list[dict], tags: tuple[str, ...], jobs: int, claim_spike: int,
          claim_limit: int, baseline: Path | None) -> tuple[str, dict, list[str]]:
    tasks = [(str(save), tags) for run in runs for save in run["saves"]]
    parsed: dict[str, dict] = {}
    if tasks:
        if jobs > 1 and len(tasks) > 1:
            with ProcessPoolExecutor(max_workers=jobs) as pool:
                for result in pool.map(parse_save_task, tasks):
                    parsed[result["path"]] = result
        else:
            for task in tasks:
                result = parse_save_task(task)
                parsed[result["path"]] = result

    warnings: list[str] = []
    data: dict = {"tags": list(tags), "runs": []}
    md: list[str] = ["# Зведення прогонів-спостережень\n"]

    heads = {r["manifest"].get("repository", {}).get("head") for r in runs if r["manifest"]}
    heads.discard(None)
    if len(heads) > 1:
        warnings.append("Прогони зроблено з РІЗНИХ комітів: " + ", ".join(sorted(h[:8] for h in heads)))
    dirty = [r["name"] for r in runs if r["manifest"].get("repository", {}).get("dirty")]
    if dirty:
        warnings.append("Брудне дерево (не офіційний результат) у прогонах: " + ", ".join(dirty))
    unfinished = [f"{r['name']}={r['manifest'].get('status')}" for r in runs
                  if r["manifest"] and r["manifest"].get("status") != "completed"]
    if unfinished:
        warnings.append("Прогони без статусу completed: " + ", ".join(unfinished))
    for run in runs:
        if not run["saves"]:
            warnings.append(f"Прогін {run['name']}: немає checkpoint_*.eu4")
        if run["dir"] is not None and run["log"] is None:
            warnings.append(f"Прогін {run['name']}: немає logs/error.log")
    for result in parsed.values():
        if "error" in result:
            warnings.append(f"Не прочитано {result['path']}: {result['error']}")

    md.append(f"Прогонів: {len(runs)}; теги: {', '.join(tags)}. "
              f"Межі приводів — дзеркало `check_subject_cb_limits.py`; "
              f"прапорці претензій — евристики: сплеск > {claim_spike} нових між точками, "
              f"понад {claim_limit} чужих.\n")
    md.append("Збереження — це знімки на п'ять дат: приводи й претензії, що виникли й "
              "зникли між точками, тут невидимі.\n")

    # --- per-run tables ---------------------------------------------------
    cross: dict = defaultdict(lambda: defaultdict(list))  # (tag, label) -> values
    run_cb_rows: list[list] = []
    run_claim_flags: list[str] = []
    outside_cbs = 0

    for run in runs:
        manifest = run["manifest"]
        repo = manifest.get("repository", {})
        run_data = {"name": run["name"], "seed": manifest.get("seed"),
                    "status": manifest.get("status"), "head": repo.get("head"),
                    "dirty": repo.get("dirty"), "checkpoints": []}
        md.append(f"\n## Прогін {run['name']}\n")
        bits = []
        if manifest:
            bits.append(f"зерно {manifest.get('seed')}")
            bits.append(f"статус {manifest.get('status')}")
            if repo.get("head"):
                bits.append(f"коміт `{repo['head'][:8]}`" + (" (брудне дерево)" if repo.get("dirty") else ""))
            bits.append(f"EU4 {manifest.get('game', {}).get('version')}")
        if bits:
            md.append("; ".join(bits) + "\n")

        rows = []
        previous_ids: dict[str, set] = {}
        for save_path in run["saves"]:
            save = parsed.get(str(save_path))
            if not save or "error" in save:
                continue
            label = checkpoint_label(save_path)
            date = save.get("date")
            cp = {"label": label, "date": date, "seed": save.get("seed"),
                  "player": save.get("player"), "tags": {}}
            for tag in tags:
                m = tag_metrics(save, tag)
                ids = set(m["claims_foreign_ids"]) | set(m["claims_permanent_ids"])
                new = None if tag not in previous_ids else len(ids - previous_ids[tag])
                previous_ids[tag] = ids
                flag = ""
                total = m["claims_foreign"] + m["claims_permanent"]
                if new is not None and new > claim_spike:
                    flag = "сплеск"
                    run_claim_flags.append(f"прогін {run['name']}, {date}, {tag}: +{new} претензій")
                if total > claim_limit:
                    flag = (flag + "; " if flag else "") + f"понад {claim_limit}"
                    run_claim_flags.append(f"прогін {run['name']}, {date}, {tag}: {total} чужих претензій")
                m["claims_new"] = new
                m["claims_flag"] = flag
                cp["tags"][tag] = m
                rows.append([
                    run["name"], date, tag, yes_no(m["exists"]),
                    m["provinces"] if m["exists"] else 0,
                    f"{m['development']:.0f}" if m["exists"] else 0,
                    m["subjects"], f"{m['subject_development']:.0f}" if m["subjects"] else 0, m["wars"],
                    f"{m['claims_foreign']}" + (f" +{m['claims_permanent']} пост." if m["claims_permanent"] else ""),
                    "—" if new is None else f"+{new}",
                    "; ".join(filter(None, [flag] + m["notes"])),
                ])
                cross[(tag, label)]["exists"].append(m["exists"])
                if m["exists"]:
                    cross[(tag, label)]["provinces"].append(m["provinces"])
                    cross[(tag, label)]["development"].append(m["development"])
                cross[(tag, label)]["claims"].append(m["claims_foreign"] + m["claims_permanent"])
            for row in audit_subject_cbs(save, tags):
                row["run"] = run["name"]
                row["date"] = date
                cp.setdefault("subject_cbs", []).append(row)
                if not row["judged"]:
                    outside_cbs += 1
                else:
                    run_cb_rows.append([
                        run["name"], date, row["holder"], row["type"], row["target"],
                        row["start"], row["end"], row["months"], row["verdict"]])
            sub_wars = Counter(w["cb"] for w in save["wars"] if w["cb"] in SUBJECT_CB_CAPS)
            cp["subject_cb_wars"] = dict(sub_wars)
            cp["subject_cb_count"] = len(save["subject_cbs"])
            cp["dependency_count"] = len(save["dependencies"])
            cp["global_flag_count"] = len(save["global_flags"])
            cp["country_flags"] = save["country_flags"]
            run_data["checkpoints"].append(cp)
        md.append(md_table(
            ["Прогін", "Дата", "Тег", "Існує", "Провінцій", "Розвиток", "Васалів",
             "Розв. піддан.", "Воєн", "Чужих претензій", "Нових", "Нотатки"], rows))
        data["runs"].append(run_data)

    # --- cross-run summary ------------------------------------------------
    labels = sorted({label for (_, label) in cross})
    md.append("\n## Усі прогони разом\n")
    md.append("Клітинка: скільки прогонів із N мали тег; медіана провінцій [мін–макс]; "
              "медіана чужих претензій.\n")
    rows = []
    for tag in tags:
        row = [tag]
        for label in labels:
            bucket = cross.get((tag, label))
            if not bucket:
                row.append("—")
                continue
            alive = sum(bucket["exists"])
            total = len(bucket["exists"])
            if alive:
                provs = bucket["provinces"]
                row.append(f"{alive}/{total}; {statistics.median(provs):.0f} "
                           f"[{min(provs)}–{max(provs)}]; кл. {statistics.median(bucket['claims']):.0f}")
            else:
                row.append(f"0/{total}")
        rows.append(row)
    md.append(md_table(["Тег"] + labels, rows))

    # --- subject CBs ------------------------------------------------------
    md.append("\n## Приводи на васалів у знімках\n")
    problems = [r for r in run_cb_rows if r[-1] not in ("ок", "загальний, не оцінюється")]
    md.append(f"Оцінено рядків: {len(run_cb_rows)}; з порушеннями: {len(problems)}; "
              f"поза списком тегів (не оцінено): {outside_cbs}.\n")
    md.append(md_table(["Прогін", "Дата", "Тримач", "Тип", "Ціль", "Початок", "Кінець",
                        "Місяців", "Присуд"], run_cb_rows))

    md.append("\n## Підозрілі претензії\n")
    md.append("\n".join(f"- {line}" for line in run_claim_flags) + "\n" if run_claim_flags
              else "Немає (за евристиками вище).\n")

    # --- error.log --------------------------------------------------------
    logs = [(r["name"], parse_error_log(r["log"])) for r in runs if r["log"]]
    base_sigs: set | None = None
    if baseline:
        base = parse_error_log(baseline)
        base_sigs = set(base["signatures"])
        data["baseline"] = {"path": str(baseline), "records": base["records"],
                            "distinct": len(base_sigs)}
    if logs:
        md.append("\n## error.log\n")
        md.append(md_table(
            ["Прогін", "Записів", "Різних підписів"] + (["Нових проти бази"] if base_sigs is not None else []),
            [[name, log["records"], len(log["signatures"])]
             + ([len(set(log["signatures"]) - base_sigs)] if base_sigs is not None else [])
             for name, log in logs]))
        union: dict[str, list[int]] = defaultdict(lambda: [0] * len(logs))
        for index, (_, log) in enumerate(logs):
            for sig, count in log["signatures"].items():
                union[sig][index] = count
        ordered = sorted(union.items(), key=lambda kv: (-max(kv[1]), kv[0]))
        new_sigs = [(s, c) for s, c in ordered if base_sigs is not None and s not in base_sigs]
        partial = [(s, c) for s, c in ordered if 0 in c and len(logs) > 1]
        md.append(f"\nПідписів загалом: {len(union)}; лише в частині прогонів: {len(partial)}.\n")
        show = new_sigs[:40] if base_sigs is not None else ordered[:30]
        title = "Нові проти бази (до 40)" if base_sigs is not None else "Найчастіші (до 30)"
        md.append(f"\n### {title}\n")
        md.append(md_table(["Кількість по прогонах", "Підпис"],
                           [[" / ".join(str(n) for n in c), s[:170]] for s, c in show]))
        data["error_log"] = {
            "runs": {name: {"records": log["records"], "distinct": len(log["signatures"])}
                     for name, log in logs},
            "new_vs_baseline": [s for s, _ in new_sigs],
            "partial": [s for s, _ in partial],
            "top": [{"signature": s, "counts": c} for s, c in ordered[:100]],
        }

    if warnings:
        md.insert(1, "\n**Попередження**\n\n" + "\n".join(f"- {w}" for w in warnings) + "\n")
    return "\n".join(md), data, warnings


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------

SELF_TEST_SAVE = """EU4txt
date=1500.1.1
multiplayer_random_seed=1001
player="O00"
flags={
\tplc_union_outcome_flag=1446.7.10
}
unrelated={
\tinner={
\t\tclaims={ AAA }
\t}
}
provinces={
-1={
\t\tname="Alpha"
\t\towner="KIE"
\t\tbase_tax=3.000
\t\tbase_production=4.000
\t\tbase_manpower=5.000
\t\tclaims={
\t\t\tMOS KIE
\t\t}
\t\thistory={
\t\t\towner="ZZZ"
\t\t\tbase_tax=99.000
\t\t}
}
-2={
\t\tname="Beta"
\t\towner="MOS"
\t\tbase_tax=1.000
\t\tbase_production=1.000
\t\tbase_manpower=1.000
\t\tclaims={ KIE }
\t\tpermanent_claims={
\t\t\tKIE
\t\t}
}
}
countries={
\tKIE={
\t\tgovernment_name="ruthenian_principality_reform"
\t\tcapital=280
\t\traw_development=12.000
\t\tflags={
\t\t\tkie_test_flag=1499.5.5
\t\t}
\t\tinner={
\t\t\tcapital=999
\t\t}
\t}
\tMOS={
\t\traw_development=3.000
\t}
}
diplomacy={
\tdependency={
\t\tfirst="MOS"
\t\tsecond="KIE"
\t\tsubject_type="vassal"
\t\tstart_date=1460.1.1
\t}
\tcasus_belli={
\t\ttype="cb_vassalize_mission"
\t\tfirst="KIE"
\t\tsecond="MOS"
\t\tstart_date=1490.1.1
\t\tend_date=1500.1.1
\t}
\tcasus_belli={
\t\ttype="cb_force_tributary_mission"
\t\tfirst="KIE"
\t\tsecond="LIT"
\t\tstart_date=1490.1.1
\t}
\talliance={
\t\tfirst="KIE"
\t\tsecond="MOS"
\t}
}
active_war={
\tname="Test War"
\thistory={
\t\t1499.1.1={
\t\t\tadd_attacker="KIE"
\t\t}
\t\t1499.1.1={
\t\t\tadd_defender="MOS"
\t\t}
\t\t1499.6.1={
\t\t\trem_defender="MOS"
\t\t}
\t\t1499.6.1={
\t\t\tadd_defender="LIT"
\t\t}
\t}
\ttake_capital={
\t\tcasus_belli="cb_vassalize_mission"
\t}
}
income_statistics={
\tx=1
}
"""

SELF_TEST_LOG = """[pdx_localize.cpp:1063]: Error in localization value! Key: "a"
[triggerimplementation.cpp:38551]: Script error! Token: "has_reform" on 1500.2.3

[triggerimplementation.cpp:38551]: Script error! Token: "has_reform" on 1501.4.5
continuation line that is not a record
"""


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        save_path = Path(tmp) / "checkpoint_1500.eu4"
        save_path.write_text(SELF_TEST_SAVE, encoding="utf-8")
        log_path = Path(tmp) / "error.log"
        log_path.write_text(SELF_TEST_LOG, encoding="utf-8")
        save = parse_save(str(save_path), ("KIE", "MOS"))
        log = parse_error_log(log_path)

    def expect(name, got, want):
        if got != want:
            print(f"FAIL {name}: got {got!r}, want {want!r}")
            return 1
        return 0

    failures = 0
    failures += expect("date", save["date"], "1500.1.1")
    failures += expect("seed", save["seed"], "1001")
    failures += expect("global flag", save["global_flags"], {"plc_union_outcome_flag": "1446.7.10"})
    failures += expect("owned KIE", save["owned"].get("KIE"), [1, 12.0])
    failures += expect("history owner ignored", "ZZZ" in save["owned"], False)
    failures += expect("owned MOS", save["owned"].get("MOS"), [1, 3.0])
    kie = tag_metrics(save, "KIE")
    failures += expect("KIE foreign claims", kie["claims_foreign"], 1)
    failures += expect("KIE permanent claims", kie["claims_permanent"], 1)
    failures += expect("KIE own claim ignored", save["claims"]["KIE"]["own"], 1)
    failures += expect("MOS claims", tag_metrics(save, "MOS")["claims_foreign"], 1)
    failures += expect("KIE subjects", kie["subjects"], 0)
    failures += expect("MOS subjects", tag_metrics(save, "MOS")["subjects"], 1)
    failures += expect("KIE is a subject of MOS", kie["notes"],
                       ["у підданстві MOS (vassal)", "війн за приводом на васала: 1"])
    failures += expect("KIE active wars", kie["wars"], 1)
    failures += expect("MOS left the war", tag_metrics(save, "MOS")["wars"], 0)
    failures += expect("country capital", save["countries"]["KIE"]["capital"], "280")
    failures += expect("country flags", save["country_flags"], {"KIE": {"kie_test_flag": "1499.5.5"}})
    failures += expect("alliance not a CB", len(save["subject_cbs"]), 2)
    verdicts = {r["type"]: r["verdict"] for r in audit_subject_cbs(save)}
    failures += expect("vassalize 120 months", verdicts["cb_vassalize_mission"], "одночасно 2")
    failures += expect("missing end_date", "без end_date" in verdicts["cb_force_tributary_mission"], True)
    outside = audit_subject_cbs(save, ("MOS",))
    failures += expect("holders outside the list are not judged",
                       [r["judged"] for r in outside], [False, False])
    failures += expect("war cb", save["wars"][0]["cb"], "cb_vassalize_mission")
    failures += expect("log records", log["records"], 3)
    failures += expect("log signatures", len(log["signatures"]), 2)
    failures += expect("log date collapse",
                       log["signatures"]['triggerimplementation.cpp: Script error! Token: "has_reform" on DATE'], 2)
    print("SELF-TEST FAILED" if failures else "SELF-TEST PASS")
    return 1 if failures else 0


# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("paths", nargs="*", help="batch dir, run dir or .eu4 files")
    parser.add_argument("--tags", default=",".join(DEFAULT_TAGS), help="comma-separated tags")
    parser.add_argument("--baseline", type=Path, help="clean error.log to diff signatures against")
    parser.add_argument("--out", type=Path, help="write Markdown here (default: <batch>/summary.md)")
    parser.add_argument("--no-json", action="store_true", help="do not write summary.json")
    parser.add_argument("--jobs", type=int, default=4, help="parallel save parsers")
    parser.add_argument("--claim-spike", type=int, default=CLAIM_SPIKE)
    parser.add_argument("--claim-limit", type=int, default=CLAIM_LIMIT)
    parser.add_argument("--self-test", action="store_true", help="parse a built-in synthetic save")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.self_test:
        return self_test()
    if not args.paths:
        parser.error("give a batch/run directory or .eu4 files (or --self-test)")

    runs = discover(args.paths)
    if not runs:
        print("Nothing to summarise.")
        return 1
    tags = tuple(t.strip().upper() for t in args.tags.split(",") if t.strip())
    markdown, data, warnings = build(runs, tags, max(1, args.jobs), args.claim_spike,
                                     args.claim_limit, args.baseline)

    out = args.out
    batch_dir = next((Path(p) for p in args.paths if Path(p).is_dir()), None)
    if out is None and batch_dir is not None:
        out = batch_dir / "summary.md"
    if out is not None:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(markdown, encoding="utf-8", newline="\n")
        if not args.no_json:
            out.with_suffix(".json").write_text(
                json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print(f"Wrote {out}" + ("" if args.no_json else f" and {out.with_suffix('.json').name}"))
        for warning in warnings:
            print(f"WARNING: {warning}")
    else:
        print(markdown)
    return 0


if __name__ == "__main__":
    sys.exit(main())
