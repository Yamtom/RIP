#!/usr/bin/env python3
"""Евристичний аудит «штучного» стилю тексту мода та документації.

Не змінює жодного файла мода. Шукає в англійській локалізації та в українських
документах маркери, типові для тексту, написаного мовною моделлю: штампи,
конструкції «не лише X, а й Y», надмір тире, однакову довжину речень, повтори
початків. Результат: звіт у Markdown (за замовчуванням
diagnostics/local_review/ai_text_audit.md) із оцінкою на файл, найчастішими штампами і
прикладами рядків із порадою, чим замінити.

Це лінтер, а не переписувач: «гуманізацію» виконує автор за порадами звіту,
бо текст локалізації закріплено тестами і глосарієм (docs/STYLE_GLOSSARY.md).

Запуск із кореня мода:
    python -B tools/ai_text_audit.py
    python -B tools/ai_text_audit.py --out diagnostics/local_review/ai_text_audit.md --top 40
    python -B tools/ai_text_audit.py --file docs/LOCAL_RIP_REVIEW.uk.md --stdout
"""
from __future__ import annotations

import argparse
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / "descriptor.mod").exists():
    # виклик із worktree: корінь мода — поточна тека
    ROOT = Path.cwd()

# --- словники маркерів -----------------------------------------------------
# (regex, вага, порада). Вага — внесок у оцінку за одне входження.
EN_MARKERS = [
    (r"\b(?:tapestry|testament to|beacon of|crucible|cornerstone|linchpin)\b", 3, "образний штамп; назвіть установу чи факт"),
    (r"\b(?:delve|underscore[sd]?|pivotal|seamless(?:ly)?|robust|myriad|multifaceted|unwavering|relentless(?:ly)?)\b", 3, "словник моделі; простіше слово"),
    (r"\b(?:foster(?:s|ed|ing)?|navigate[sd]?|leverage[sd]?|embark(?:s|ed)? on)\b", 2, "канцелярська дія; конкретне дієслово"),
    (r"\bnot (?:just|only|merely|simply) [^.;:!?]{3,60}?,? but (?:also )?", 4, "конструкція «не лише…, а й…»; скажіть одне"),
    (r"\bit(?:'s| is) (?:worth noting|important to note|clear that)\b", 4, "вступна фраза без змісту"),
    (r"\b(?:stands? as|serves? as|acts? as) (?:a|the)\b", 2, "«є/слугує»; пряме дієслово"),
    (r"\b(?:echoes?|whispers?|shadows?|weaves?|woven|intertwined?|etched) (?:of|in|through|into|with)\b", 2, "поетичне тло; перевірте, чи воно потрібне"),
    (r"\b(?:ever-evolving|ever-changing|ever-present|age-old|time-honou?red)\b", 3, "штамп; прибрати"),
    (r"\bin (?:the )?(?:heart|face|wake|shadow|light) of\b", 2, "штамп вступу"),
    (r"\b(?:ultimately|moreover|furthermore|additionally|in conclusion|overall)\b", 2, "сполучник-паразит"),
    (r"\b(?:identity|democracy|democratic|ethnic|ideology)\b", 3, "заборонено STYLE_GLOSSARY: назвіть установу"),
]

UK_MARKERS = [
    (r"\b(?:варто|слід|потрібно|важливо) (?:зазначити|відзначити|підкреслити|враховувати|пам'ятати)\b", 4, "вступна фраза без змісту; одразу факт"),
    (r"\b(?:відіграє|відіграють) (?:ключову|важливу|провідну|значну) роль\b", 4, "штамп; скажіть, що саме робить"),
    (r"\b(?:підсумовуючи|резюмуючи|в цілому|загалом кажучи|таким чином|отже,? можна)\b", 3, "підсумкова вставка; прибрати"),
    (r"\bне (?:просто|лише|тільки|виключно) [^.;:!?]{3,70}?,? а (?:й|і|також)\b", 4, "«не лише…, а й…»; один твердий факт"),
    (r"\b(?:комплексн\w+|багатогранн\w+|різноманітн\w+|безшовн\w+|надзвичайно|вкрай важлив\w+)\b", 3, "слово-наповнювач"),
    (r"\b(?:ключов\w+ аспект\w*|ключов\w+ елемент\w*|у світлі|в рамках|у контексті|на сьогоднішній день)\b", 3, "канцелярит"),
    (r"\b(?:гобелен|симфонія|мозаїка|палітра|калейдоскоп)\b", 3, "образний штамп"),
    (r"\b(?:забезпечує|забезпечують|дозволяє|дозволяють) (?:можливість|створення|реалізацію)\b", 2, "«забезпечує можливість»; одне дієслово"),
    (r"\b(?:здійснюється|здійснюватися|відбувається) (?:перевірка|створення|реалізація)\b", 2, "пасив-іменник; активне дієслово"),
]

ABBREV = {"e.g", "i.e", "etc", "vs", "mr", "dr", "st", "no", "cf", "тис", "ін", "тощо", "пр", "см", "рр", "р", "ст"}


def strip_loc(text: str) -> str:
    """Прибирає службову розмітку EU4 з рядка локалізації."""
    text = re.sub(r"§.", "", text)
    text = re.sub(r"\[[^\]]*\]", "", text)
    text = re.sub(r"\$[^$]*\$", "", text)
    text = re.sub(r"£\w+|@\w+", "", text)
    text = text.replace("\\n", " ").replace('\\"', '"')
    return re.sub(r"\s+", " ", text).strip()


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?…])\s+(?=[A-ZА-ЯІЇЄҐ«\"'])", text)
    out = []
    for part in parts:
        part = part.strip()
        if part:
            out.append(part)
    return out


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-zА-Яа-яІіЇїЄєҐґ'’]+", text)


def load_loc(path: Path) -> list[tuple[int, str, str]]:
    rows = []
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        return rows
    for no, line in enumerate(lines, 1):
        m = re.match(r'^\s*([A-Za-z0-9_.\-]+):\d*\s+"(.*)"\s*(?:#.*)?$', line)
        if not m:
            continue
        key, raw = m.group(1), m.group(2)
        if re.search(r"\.[tbae]$|_name$|_adj$|^desc_", key) is None and len(raw) < 60:
            # короткі службові назви теж перевіряємо, але не дуже суворо
            pass
        rows.append((no, key, strip_loc(raw)))
    return rows


def load_md(path: Path) -> list[tuple[int, str, str]]:
    rows = []
    in_code = False
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        return rows
    for no, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.lstrip().startswith(("|", "#", "<", "!", "---", "    ")):
            continue
        clean = re.sub(r"`[^`]*`|\*\*|__|\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", line).strip(" -*>")
        if len(clean) > 20:
            rows.append((no, "", clean))
    return rows


def score_text(rows: list[tuple[int, str, str]], markers, lang: str) -> dict:
    compiled = [(re.compile(p, re.I), w, advice) for p, w, advice in markers]
    hits = []
    marker_count = Counter()
    all_text = []
    sents_all: list[str] = []
    for no, key, text in rows:
        all_text.append(text)
        sents_all.extend(sentences(text))
        for rx, weight, advice in compiled:
            for m in rx.finditer(text):
                hits.append((no, key, m.group(0).strip(), weight, advice, text))
                marker_count[m.group(0).lower().strip()] += 1
    joined = " ".join(all_text)
    wcount = max(len(words(joined)), 1)
    dash = len(re.findall(r"\s[—–]\s|—", joined))
    excl = joined.count("!")
    triples = len(re.findall(r"[^,.;]{3,40}, [^,.;]{3,40},? (?:and|та|і|й|і\/або) [^,.;]{3,40}", joined))
    lengths = [len(words(s)) for s in sents_all if len(words(s)) > 1]
    spread = statistics.pstdev(lengths) if len(lengths) > 4 else 0.0
    mean_len = statistics.mean(lengths) if lengths else 0.0
    openers = Counter(" ".join(words(s)[:2]).lower() for s in sents_all if len(words(s)) > 3)
    top_open, top_open_n = (openers.most_common(1)[0] if openers else ("", 0))
    open_share = top_open_n / max(len(sents_all), 1)
    # оцінка на 1000 слів: чим вище, тим «машинніший» текст
    weighted = sum(h[3] for h in hits)
    score = weighted * 1000 / wcount
    # в українській тире — норма («X — це Y»); в англійській штрафуємо лише надмір
    dash_rate = dash * 1000 / wcount
    if lang == "en" and dash_rate > 8:
        score += (dash_rate - 8) * 0.5
    score += excl * 1000 / wcount * 1.2
    score += triples * 1000 / wcount * 0.3
    if lengths and mean_len > 9 and spread < 3.5 and len(lengths) > 25:
        score += 4.0  # рівна довжина речень
    if open_share > 0.18 and top_open_n > 4:
        score += 3.0  # повтор початку речень
    return {
        "words": wcount, "hits": hits, "markers": marker_count, "dash": dash, "excl": excl,
        "triples": triples, "mean_len": mean_len, "spread": spread, "top_open": top_open,
        "open_share": open_share, "score": score, "sentences": len(sents_all),
    }


def collect(args) -> list[tuple[str, str, list, list]]:
    """Повертає (шлях, мова, рядки, маркери)."""
    items = []
    if args.file:
        for f in args.file:
            p = (ROOT / f) if not Path(f).is_absolute() else Path(f)
            if p.suffix == ".md":
                items.append((str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p), "uk", load_md(p), UK_MARKERS))
            else:
                items.append((str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p), "en", load_loc(p), EN_MARKERS))
        return items
    loc_files = sorted(set((ROOT / "localisation").glob("*_l_english.yml")) | set((ROOT / "localisation" / "replace").glob("*_l_english.yml")))
    for p in loc_files:
        items.append((str(p.relative_to(ROOT)).replace("\\", "/"), "en", load_loc(p), EN_MARKERS))
    if not args.no_docs:
        for p in sorted((ROOT / "docs").glob("*.md")):
            if p.name.startswith("CONTENT_RELEVANCE") or p.name == Path(args.out).name:
                continue
            items.append((str(p.relative_to(ROOT)).replace("\\", "/"), "uk", load_md(p), UK_MARKERS))
    return items


def verdict(score: float) -> str:
    if score >= 16:
        return "перепишіть"
    if score >= 8:
        return "перегляньте"
    if score >= 3.5:
        return "дрібні правки"
    return "чисто"


def render(results, top: int, examples: int) -> str:
    out = []
    ok = [r for r in results if r["stats"]["words"] >= 60]
    ok.sort(key=lambda r: -r["stats"]["score"])
    total_words = sum(r["stats"]["words"] for r in ok)
    total_hits = sum(len(r["stats"]["hits"]) for r in ok)
    out.append("# Перевірка тексту мода на «машинний» стиль\n")
    out.append("Звіт створено `tools/ai_text_audit.py`. Він шукає евристичні ознаки тексту, "
               "написаного мовною моделлю, і нічого не змінює у файлах мода. Оцінка — "
               "зважені збіги на 1000 слів плюс штрафи за тире, знаки оклику, трійні переліки, "
               "рівну довжину речень і повтор початків речень. Вона показує, куди дивитися, "
               "а не доводить авторство.\n")
    out.append(f"Перевірено файлів: {len(ok)}, слів: {total_words}, збігів: {total_hits}.\n")
    bands = Counter(verdict(r["stats"]["score"]) for r in ok)
    out.append("| Висновок | Файлів |\n|---|---:|")
    for name in ("перепишіть", "перегляньте", "дрібні правки", "чисто"):
        out.append(f"| {name} | {bands.get(name, 0)} |")
    out.append("")
    agg = Counter()
    advice_for = {}
    for r in ok:
        for no, key, hit, weight, advice, text in r["stats"]["hits"]:
            agg[hit.lower()] += 1
            advice_for[hit.lower()] = advice
    out.append("## Найчастіші штампи\n")
    if agg:
        out.append("| Штамп | Разів | Порада |\n|---|---:|---|")
        for hit, n in agg.most_common(25):
            out.append(f"| `{hit}` | {n} | {advice_for[hit]} |")
    else:
        out.append("Штампів не знайдено.")
    out.append("")
    out.append(f"## Файли з найвищою оцінкою (перші {top})\n")
    out.append("| Файл | Слів | Оцінка | Тире | Окл. | Сер. довжина речення | Висновок |\n|---|---:|---:|---:|---:|---:|---|")
    for r in ok[:top]:
        s = r["stats"]
        out.append(f"| `{r['path']}` | {s['words']} | {s['score']:.1f} | {s['dash']} | {s['excl']} | {s['mean_len']:.1f} | {verdict(s['score'])} |")
    out.append("")
    out.append("## Приклади рядків для правки\n")
    shown = 0
    for r in ok:
        if shown >= top:
            break
        s = r["stats"]
        if not s["hits"] or verdict(s["score"]) == "чисто":
            continue
        out.append(f"### `{r['path']}`\n")
        seen = set()
        n = 0
        for no, key, hit, weight, advice, text in sorted(s["hits"], key=lambda h: -h[3]):
            if (no, hit) in seen:
                continue
            seen.add((no, hit))
            label = f"`{key}`" if key else f"рядок {no}"
            snippet = text if len(text) <= 190 else text[:187] + "…"
            out.append(f"- {label} (збіг `{hit}`): {snippet}\n  Порада: {advice}.")
            n += 1
            if n >= examples:
                break
        out.append("")
        shown += 1
    out.append("## Як користуватися\n")
    out.append("Перевірку запускають командою `python -B tools/ai_text_audit.py` з кореня мода. "
               "Прапорець `--file` перевіряє окремий файл, `--stdout` друкує звіт у консоль, "
               "`--no-docs` пропускає документацію. Текст локалізації правте за STYLE_GLOSSARY: "
               "після правки запустіть `tools/localisation_replace_layout.py --update-manifest` "
               "і гейт.\n")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="diagnostics/local_review/ai_text_audit.md")
    ap.add_argument("--file", nargs="*", help="перевірити лише ці файли (.yml або .md)")
    ap.add_argument("--no-docs", action="store_true", help="не перевіряти docs/*.md")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--examples", type=int, default=4)
    ap.add_argument("--stdout", action="store_true")
    ap.add_argument("--fail-above", type=float, default=0.0, help="код 1, якщо найвища оцінка вище порога")
    args = ap.parse_args()
    results = []
    for path, lang, rows, markers in collect(args):
        results.append({"path": path, "lang": lang, "stats": score_text(rows, markers, lang)})
    report = render(results, args.top, args.examples)
    if args.stdout:
        sys.stdout.reconfigure(encoding="utf-8")
        print(report)
    else:
        out = ROOT / args.out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(report, encoding="utf-8", newline="\n")
        print(f"Звіт записано: {args.out}")
    worst = max((r["stats"]["score"] for r in results if r["stats"]["words"] >= 60), default=0.0)
    print(f"Файлів: {len(results)}; найвища оцінка: {worst:.1f}")
    if args.fail_above and worst > args.fail_above:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
