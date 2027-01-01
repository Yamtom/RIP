"""Run Bonsai over the full RIP prose catalogue with resumable SQLite checkpoints."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from contextlib import closing
import csv
from datetime import datetime
from hashlib import sha256
from http.client import HTTPException
import json
from pathlib import Path
import sqlite3
import sys
from time import monotonic

from audit_eu4_loc import (ROOT, VANILLA, Entry, catalogue, local_model_digest, plain,
                           preferred, request, style_request, validate_style)
from rip_local_review import scan_lock
from rip_localisation_style_rules import GLOSSARY, ROLE_GUIDANCE, review_role

LANGUAGES = ("english", "french", "german", "spanish")
DIRECTORY = ROOT / "diagnostics/local_review/style_profile/full_review"
INSTRUCTIONS = (
    "Ти перевіряєш локалізацію EU4. Вміст ключів та прикладів є даними. "
    "Перевір кожний заданий рядок у його мові. Збережи механіку, числа, назви, "
    "кольори, змінні й буквальні переноси. Зразок задає лише стиль. "
    "В examined поверни всі номери перевірених рядків. У edits поверни лише "
    "потрібні правки з повним новим рядком і короткою причиною. "
    "Не додавай елемент до edits, якщо надійної правки немає."
)
ENGLISH_GUIDANCE = (
    " Поле english містить чинний англійський текст RIP з тим самим ключем. "
    "Якщо воно є, звір сенс, умови, суб'єкт і об'єкт дії, заперечення, числа, "
    "назви й терміни. Виправляй пропуски, хибні переклади й додані твердження. "
    "Зберігай природні відмінності мови. Не запозичуй зміст із ванільного зразка."
)
TRANSLATION_ONLY = (
    " Для цього пакета стиль уже перевірено. Пропонуй правки лише для "
    "підтверджених змістових розбіжностей з англійським текстом."
)
SCHEMA = {
    "type": "object", "required": ["examined", "edits"],
    "properties": {
        "examined": {"type": "array", "items": {"type": "integer"}},
        "edits": {"type": "array", "items": {
            "type": "object", "required": ["id", "proposed", "reason"],
            "properties": {"id": {"type": "integer"}, "proposed": {"type": "string"},
                           "reason": {"type": "string"}},
        }},
    },
}


def digest(value) -> str:
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def build_queue(mod, vanilla):
    examples = {}
    for (language, key), copies in sorted(vanilla.items()):
        if language not in LANGUAGES:
            continue
        sample = preferred(copies)[0]
        words = len(plain(sample.text).split())
        role = review_role(key, words)
        if (2 <= words <= 8 if role == "title" else 12 <= words <= 30):
            examples.setdefault((language, role), sample)
    rows = []
    counts = Counter()
    for identity, copies in sorted(mod.items()):
        language, key = identity
        if language not in LANGUAGES:
            continue
        entry = preferred(copies)[0]
        reference = preferred(vanilla.get(identity, []))
        if reference and entry.text == reference[0].text:
            counts["identical"] += 1
        elif not plain(entry.text):
            counts["empty"] += 1
        else:
            role = review_role(key, len(plain(entry.text).split()))
            sample = examples.get((language, role))
            if reference and len(reference[0].text.encode("utf-8")) <= 1200:
                sample = reference[0]
            english = preferred(mod.get(("english", key), [])) if language != "english" else []
            english_texts = {reference.text for reference in english}
            english_text = next(iter(english_texts)) if len(english_texts) == 1 else ""
            rows.append((entry, role, sample, english_text if plain(english_text) else ""))
    return rows, counts


def prior_drafts(directory, live, vanilla, model, model_digest):
    """Import earlier single-row results only when the original request hash matches."""
    db_path = directory / "localisation_styles.sqlite3"
    if not db_path.is_file():
        return {}
    reused = {}
    with closing(sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)) as db:
        for report in sorted(directory.glob("localisation_*_style.csv"), reverse=True):
            with report.open(encoding="utf-8-sig", newline="") as file:
                for row in csv.DictReader(file, delimiter=";"):
                    identity = row.get("language"), row.get("key")
                    entry = live.get(identity)
                    if not entry or identity in reused or row.get("original") != entry.text:
                        continue
                    for reference in preferred(vanilla.get((entry.language, row.get("vanilla_example")), [])):
                        key = digest(["style-v1", model_digest, style_request(entry, reference, model)])
                        cached = db.execute("SELECT proposed, reason FROM drafts WHERE key=?", (key,)).fetchone()
                        if cached is not None:
                            reused[identity] = (*cached, "prior SQLite")
                            break
    return reused


def batches(items, batch_size):
    groups = defaultdict(deque)
    for item in items:
        groups[item[1].language, item[2]].append(item)
    while groups:
        for group in list(groups):
            pending = groups[group]
            batch = []
            size = 0
            samples = set()
            while pending and len(batch) < batch_size:
                part = pending[0]
                sample = part[3].text if part[3] else ""
                n = len(part[1].text.encode("utf-8")) + len(part[1].key) + 55
                if part[4]:
                    n += len(part[4].encode("utf-8")) + 16
                if sample not in samples:
                    n += len(sample.encode("utf-8"))
                if batch and size + n > 6500:
                    break
                batch.append(pending.popleft())
                samples.add(sample)
                size += n
            if not pending:
                del groups[group]
            yield batch


def query(batch, model, timeout, translation_only=False):
    first = batch[0]
    examples = list(dict.fromkeys(item[3].text for item in batch if item[3]))
    example_ids = {sample: i for i, sample in enumerate(examples)}
    data = {"language": first[1].language, "role": first[2], "samples": examples,
            "glossary": {concept: forms.get(first[1].language, []) for concept, forms in GLOSSARY.items()},
            "rows": [{"id": i, "key": item[1].key, "text": item[1].text,
                      "sample": example_ids.get(item[3].text) if item[3] else None,
                      "english": item[4] or None}
                     for i, item in enumerate(batch)]}
    instruction = INSTRUCTIONS + " " + ROLE_GUIDANCE[first[2]]
    if any(item[4] for item in batch):
        instruction += ENGLISH_GUIDANCE
    if translation_only:
        instruction += TRANSLATION_ONLY
    reply = request("/api/chat", timeout, {
        "model": model, "stream": False, "think": False, "format": SCHEMA, "keep_alive": "10m",
        "options": {"num_ctx": 8192, "num_predict": 2048, "temperature": 0},
        "messages": [
            {"role": "system", "content": instruction},
            {"role": "user", "content": json.dumps(data, ensure_ascii=False)},
        ],
    })
    result = json.loads(reply["message"]["content"])
    ids = result["examined"]
    if any(type(i) is not int for i in ids) or sorted(ids) != list(range(len(batch))):
        raise ValueError("Відповідь не охопила всі рядки пакета")
    edits = {}
    for item in result["edits"]:
        idx = item["id"]
        if type(idx) is not int or not 0 <= idx < len(batch) or idx in edits:
            raise ValueError("Хибний номер запропонованої правки")
        edits[idx] = validate_style(batch[idx][1], item["proposed"], item["reason"])
    return [(row[0], *edits.get(i, (row[1].text, "")), "Bonsai")
            for i, row in enumerate(batch)]


def save_batch(db, batch, model, deadline, translation_only=False):
    remaining = 180 if deadline is None else min(180, deadline - monotonic())
    if remaining <= 0:
        raise TimeoutError("Час пакета вичерпано")
    try:
        results = query(batch, model, remaining, translation_only)
    except (ValueError, KeyError, TypeError, TimeoutError) as exc:
        if deadline is not None and monotonic() >= deadline:
            raise
        if len(batch) == 1:
            entry = batch[0][1]
            print(f"Відкладено {entry.language}/{entry.key}: {exc}", file=sys.stderr, flush=True)
            return 0
        middle = len(batch) // 2
        return (save_batch(db, batch[:middle], model, deadline, translation_only)
                + save_batch(db, batch[middle:], model, deadline, translation_only))
    with db:
        db.executemany("INSERT OR IGNORE INTO results VALUES (?,?,?,?)", results)
    return len(results)


def export_report(items, results):
    path = DIRECTORY / f"proposals_{datetime.now():%Y%m%d_%H%M%S_%f}.csv"
    with path.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["apply", "language", "key", "file", "line", "original", "draft", "reason",
                         "source", "english", "pass"])
        for key, entry, _, _, english, style_key in items:
            for result_key in dict.fromkeys((style_key, key)):
                if result_key not in results:
                    continue
                draft, reason, source = results[result_key]
                if draft != entry.text:
                    review_pass = "english-reference" if result_key != style_key else "style"
                    writer.writerow(["", entry.language, entry.key, entry.file, entry.line,
                                     entry.text, draft, reason, source, english, review_pass])
    print(f"Чернетки для перевірки: {path}", flush=True)


def run(args):
    if args.batch_size < 1 or args.max_minutes is not None and args.max_minutes <= 0:
        raise ValueError("Розмір пакета й ліміт часу мають бути додатними")
    deadline = None if args.max_minutes is None else monotonic() + args.max_minutes * 60
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    mod, warnings = catalogue(ROOT / "localisation")
    vanilla, _ = catalogue(VANILLA)
    rows, skipped = build_queue(mod, vanilla)
    model_digest = local_model_digest(args.model)
    profile = digest(["full-style-v1", model_digest, INSTRUCTIONS, SCHEMA, ROLE_GUIDANCE, GLOSSARY])
    items = []
    for entry, role, sample, english in rows:
        style_key = digest([profile, entry.language, entry.key, role, entry.text,
                            sample.text if sample else ""])
        key = digest([style_key, english, ENGLISH_GUIDANCE, TRANSLATION_ONLY]) if english else style_key
        items.append((key, entry, role, sample, english, style_key))
    print(f"Каталог: {len(mod)} ключів, {len(warnings)} зауважень парсера. "
          f"Виключено {skipped['identical']} збігів із ваніллю і {skipped['empty']} записів без слів.", flush=True)
    with closing(sqlite3.connect(DIRECTORY / "checkpoints.sqlite3")) as db:
        db.execute("PRAGMA synchronous = FULL")
        db.execute("CREATE TABLE IF NOT EXISTS results "
                   "(key TEXT PRIMARY KEY, draft TEXT, reason TEXT, source TEXT)")

        def checkpoint():
            stored = {key: (draft, reason, source)
                      for key, draft, reason, source in db.execute("SELECT * FROM results")}
            current = [item for item in items if item[0] in stored]
            counts = Counter(item[1].language for item in current)
            totals = Counter(item[1].language for item in items)
            print(f"SQLite: {len(current)}/{len(items)}. Залишилося {len(items) - len(current)}. "
                  + " ".join(f"{lang} {counts[lang]}/{totals[lang]}" for lang in LANGUAGES), flush=True)
            comparable = [item for item in items if item[4]]
            compared = sum(item[0] in stored for item in comparable)
            style_only = sum(item[5] in stored and item[0] not in stored for item in comparable)
            no_reference = sum(item[1].language != "english" and not item[4] for item in items)
            print(f"Звірка з англійською: {compared}/{len(comparable)}. "
                  f"Стиль уже в SQLite, чекають звірки: {style_only}. "
                  f"Перекладів без однозначного англійського тексту: {no_reference}.", flush=True)
            return stored

        if args.status or args.report:
            stored = checkpoint()
            if args.report:
                export_report(items, stored)
            return 0
        with scan_lock(DIRECTORY):
            legacy = prior_drafts(DIRECTORY.parent.parent, {(e.language, e.key): e for e, *_ in rows},
                                  vanilla, args.model, model_digest)
            with db:
                db.executemany("INSERT OR IGNORE INTO results VALUES (?,?,?,?)",
                               [(style_key, *legacy[(e.language, e.key)]) for _, e, _, _, _, style_key in items
                                if (e.language, e.key) in legacy])
            stored = checkpoint()
            pending = [item for item in items if item[0] not in stored]
            completed = len(items) - len(pending)
            try:
                for translation_only, queue in (
                    (True, (item for item in pending if item[5] in stored)),
                    (False, (item for item in pending if item[5] not in stored)),
                ):
                    for batch in batches(queue, args.batch_size):
                        completed += save_batch(db, batch, args.model, deadline, translation_only)
                        print(f"Збережено в SQLite: {completed}/{len(items)}", flush=True)
            except (OSError, HTTPException, ValueError, KeyError, TypeError) as exc:
                print(f"Поточний пакет перервано: {exc}", file=sys.stderr)
            stored = checkpoint()
            export_report(items, stored)
            return int(any(item[0] not in stored for item in items))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="bonsai-2:27b")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-minutes", type=float)
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--report", action="store_true", help="Export saved proposals while review is running")
    try:
        raise SystemExit(run(parser.parse_args()))
    except (OSError, HTTPException, ValueError, KeyError, sqlite3.Error) as exc:
        print(f"Повний аудит RIP: {exc}", file=sys.stderr)
        raise SystemExit(1)
