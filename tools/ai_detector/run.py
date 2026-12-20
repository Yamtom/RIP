#!/usr/bin/env python3
"""Командний рядок локального детектора ШІ-тексту для мода RIP.

    python run.py check                       # середовище: torch, CUDA, пам'ять
    python run.py chunks --scope mod          # лише розбиття на фрагменти, без GPU
    python run.py calibrate --n 300           # поріг за ванільною локалізацією EU4
    python run.py scan --scope mod            # перевірка тексту мода, звіт у docs/
    python run.py scan --file docs/X.uk.md    # окремий файл
    python run.py suggest --limit 20          # пропозиції переписування (експериментально)

Поріг береться з threshold.json, який створює calibrate: це нижній процентиль оцінок
людського тексту (ваніль EU4). Без калібрування звіт не робиться: порогів з
оригінальної статті Binoculars для Qwen не існує.
Файли мода скрипт ніколи не змінює.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))  # tools/ для ai_text_audit
import ai_text_audit as ata  # noqa: E402

THRESHOLD_FILE = HERE / "threshold.json"
DEFAULT_VANILLA = r"D:\Programs Files(x86)\Steam\steamapps\common\Europa Universalis IV"
PLACEHOLDER_RX = re.compile(r"§.|\[[^\]]*\]|\$[^$]*\$|£\w+|\\n")


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-zА-Яа-яІіЇїЄєҐґ'’]+", text))


def make_chunks(rows, min_words: int = 70, max_words: int = 220):
    """Групує сусідні рядки одного файла у фрагменти min..max слів.

    rows: [(рядок_файла, ключ, текст)]. Повертає [{'lines': [...], 'keys': [...], 'text': str}].
    Короткі рядки (до 3 слів) пропускаються: назви тегів нічого не кажуть детектору.
    """
    chunks, cur, cw = [], [], 0
    for no, key, text in rows:
        w = words(text)
        if w < 4:
            continue
        if cur and cw + w > max_words:
            if cw >= min_words:
                chunks.append(cur)
            cur, cw = [], 0
        cur.append((no, key, text))
        cw += w
    if cur and cw >= min_words:
        chunks.append(cur)
    return [{"lines": [c[0] for c in ch], "keys": [c[1] for c in ch],
             "text": "\n".join(c[2] for c in ch)} for ch in chunks]


def mod_sources(scope: str, files: list[str] | None):
    items = []
    if files:
        for f in files:
            p = Path(f) if Path(f).is_absolute() else ROOT / f
            rows = ata.load_md(p) if p.suffix == ".md" else ata.load_loc(p)
            items.append((p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p), rows))
        return items
    loc = sorted(set((ROOT / "localisation").glob("*_l_english.yml"))
                 | set((ROOT / "localisation" / "replace").glob("*_l_english.yml")))
    for p in loc:
        items.append((p.relative_to(ROOT).as_posix(), ata.load_loc(p)))
    if scope == "all":
        for p in sorted((ROOT / "docs").glob("*.md")):
            if p.name in ("LOCAL_RIP_REVIEW.uk.md", "AI_DETECTOR_REPORT.uk.md"):
                continue
            items.append((p.relative_to(ROOT).as_posix(), ata.load_md(p)))
    return items


def vanilla_chunks(n: int, seed: int = 7):
    vroot = Path(os.environ.get("EU4_DIR", DEFAULT_VANILLA)) / "localisation"
    files = sorted(vroot.glob("*_l_english.yml"))
    if not files:
        raise SystemExit(f"Ванільна локалізація не знайдена: {vroot} (задайте EU4_DIR)")
    pool = []
    for p in files:
        pool.extend(make_chunks(ata.load_loc(p)))
    random.Random(seed).shuffle(pool)
    return pool[:n]


def load_detector(args):
    sys.path.insert(0, str(HERE))
    from detector import Binoculars
    return Binoculars(args.observer, args.performer, args.quant)


def cmd_check(args):
    try:
        import torch
    except ImportError:
        print("torch не встановлено: запустіть setup_windows.ps1"); return 1
    print("torch", torch.__version__, "| CUDA:", torch.cuda.is_available())
    if torch.cuda.is_available():
        prop = torch.cuda.get_device_properties(0)
        print(f"GPU: {prop.name}, {prop.total_memory / 2**30:.1f} ГБ")
    for mod in ("transformers", "bitsandbytes", "accelerate"):
        try:
            m = __import__(mod); print(mod, getattr(m, "__version__", "ok"))
        except Exception as e:  # noqa: BLE001
            print(mod, "НЕ ПРАЦЮЄ:", str(e)[:120])
    return 0


def cmd_chunks(args):
    total = 0
    for path, rows in mod_sources(args.scope, args.file):
        n = len(make_chunks(rows))
        total += n
        if args.verbose:
            print(f"{n:4d}  {path}")
    print(f"Фрагментів: {total}")
    return 0


def cmd_calibrate(args):
    det = load_detector(args)
    scores = []
    for i, ch in enumerate(vanilla_chunks(args.n), 1):
        s = det.score(ch["text"])
        if s is not None:
            scores.append(s)
        if i % 25 == 0:
            print(f"  {i}/{args.n}", flush=True)
    scores.sort()
    q = lambda p: scores[min(len(scores) - 1, int(p * len(scores)))]  # noqa: E731
    data = {"observer": args.observer, "performer": args.performer, "quant": args.quant,
            "n": len(scores), "mean": statistics.mean(scores), "p01": q(0.01), "p05": q(0.05),
            "p50": q(0.5), "p95": q(0.95), "threshold": q(args.fpr)}
    THRESHOLD_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps(data, indent=2))
    print(f"Поріг: {data['threshold']:.4f} (частка хибних спрацьовувань на ваніллі ≈ {args.fpr:.0%})")
    return 0


def load_threshold():
    if not THRESHOLD_FILE.exists():
        raise SystemExit("Немає threshold.json: спершу `python run.py calibrate`")
    return json.loads(THRESHOLD_FILE.read_text(encoding="utf-8"))


def scan_chunks(det, args):
    thr = load_threshold()["threshold"]
    flagged, scored, skipped = [], 0, 0
    for path, rows in mod_sources(args.scope, args.file):
        for ch in make_chunks(rows):
            s = det.score(ch["text"])
            if s is None:
                skipped += 1
                continue
            scored += 1
            if s < thr:
                flagged.append({"path": path, "score": s, "lines": ch["lines"], "keys": ch["keys"], "text": ch["text"]})
    flagged.sort(key=lambda f: f["score"])
    return thr, scored, skipped, flagged


def write_report(thr, scored, skipped, flagged, args, suggestions=None):
    out = [f"# Звіт локального ШІ-детектора (Binoculars)\n",
           f"Пара моделей: `{args.observer}` і `{args.performer}`, квантизація `{args.quant}`. "
           f"Поріг `{thr:.4f}` взято з калібрування на ванільній локалізації EU4. "
           f"Оцінка нижча за поріг означає, що фрагмент статистично схожий на текст моделі. "
           f"Це підказка, а не доказ: на коротких і сильно відредагованих текстах детектор помиляється.\n",
           f"Перевірено фрагментів: {scored}, пропущено коротких: {skipped}, позначено: {len(flagged)}.\n"]
    if flagged:
        out.append("| Оцінка | Файл | Рядки | Ключі |\n|---:|---|---|---|")
        for f in flagged[:args.top]:
            keys = ", ".join(f"`{k}`" for k in f["keys"][:3]) if f["keys"][0] else ""
            out.append(f"| {f['score']:.3f} | `{f['path']}` | {f['lines'][0]}–{f['lines'][-1]} | {keys} |")
    out.append("")
    if suggestions:
        out.append("## Пропозиції переписування (експериментально)\n")
        for sg in suggestions:
            out.append(f"### `{sg['path']}`, рядки {sg['lines'][0]}–{sg['lines'][-1]}\n")
            out.append("Було:\n\n```\n" + sg["old"] + "\n```\n\nПропозиція:\n\n```\n" + sg["new"] + "\n```\n")
    path = ROOT / args.out
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"Звіт: {args.out}")


def cmd_scan(args):
    det = load_detector(args)
    thr, scored, skipped, flagged = scan_chunks(det, args)
    write_report(thr, scored, skipped, flagged, args)
    return 0


def placeholders_ok(old: str, new: str) -> bool:
    return sorted(PLACEHOLDER_RX.findall(old)) == sorted(PLACEHOLDER_RX.findall(new))


SYSTEM = ("You edit English strategy-game text for a mod about Ruthenian and Cossack lands. "
          "Rewrite the passage in a plain, concrete, human voice: name the institution or the fact, "
          "no cliches, no 'not just X but Y', no exclamation marks, no words like identity, democracy, "
          "ethnic, ideology. Keep every markup token exactly as it is (§Y, §!, [..], $..$, £..). "
          "Keep the meaning and roughly the same length. Return only the rewritten passage, line for line.")


def cmd_suggest(args):
    det = load_detector(args)
    thr, scored, skipped, flagged = scan_chunks(det, args)
    suggestions = []
    for f in flagged[:args.limit]:
        new = det.generate([{"role": "system", "content": SYSTEM}, {"role": "user", "content": f["text"]}])
        if not placeholders_ok(f["text"], new) or len(new.splitlines()) != len(f["text"].splitlines()):
            continue  # розмітка чи кількість рядків зламані: пропозицію відкидаємо
        suggestions.append({"path": f["path"], "lines": f["lines"], "old": f["text"], "new": new})
    write_report(thr, scored, skipped, flagged, args, suggestions)
    print(f"Пропозицій, що пройшли перевірку розмітки: {len(suggestions)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "chunks", "calibrate", "scan", "suggest"])
    ap.add_argument("--scope", choices=["mod", "all"], default="mod", help="mod: локалізація; all: ще docs/*.md")
    ap.add_argument("--file", nargs="*")
    ap.add_argument("--observer", default="Qwen/Qwen2.5-3B")
    ap.add_argument("--performer", default="Qwen/Qwen2.5-3B-Instruct")
    ap.add_argument("--quant", default="4bit", choices=["4bit", "8bit", "fp16"])
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--fpr", type=float, default=0.05)
    ap.add_argument("--top", type=int, default=60)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--out", default="docs/AI_DETECTOR_REPORT.uk.md")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    return {"check": cmd_check, "chunks": cmd_chunks, "calibrate": cmd_calibrate,
            "scan": cmd_scan, "suggest": cmd_suggest}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
