"""Доаналізувати тексти мода детектором Binoculars: одна команда на всі етапи.

    python -B tools/finish_ai_text_audit.py             # дорахувати все, що лишилося
    python -B tools/finish_ai_text_audit.py --status    # що вже пораховано (без відеокарти)
    python -B tools/finish_ai_text_audit.py --max-minutes 30
    python -B tools/finish_ai_text_audit.py --max-minutes 0   # лише оновити звіт

Етапи: ванільний зразок EU4 (межа для людського тексту), контрольні тексти,
завідомо написані моделлю (чутливість детектора), чотири мови локалізації, docs/*.md.
Кожна оцінка одразу лягає у контрольну точку з ключем за хешем тексту, тож
перерваний прогін продовжується, а змінений рядок рахується заново.
Файлів мода скрипт не змінює. Низька оцінка є підказкою, а не доказом авторства.
"""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import random
import re
import signal
import subprocess
import sys
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from ai_detector_preprod import PRESETS, load_detector, query_gpu  # noqa: E402
from audit_eu4_loc import NUMBER, VANILLA, catalogue, plain, preferred  # noqa: E402
from rip_local_review import scan_lock  # noqa: E402
from train_vanilla_style import LANGUAGES, generator_owned_loc_files  # noqa: E402

PRESET = "qwen25-3b-4bit"
VENV_PYTHON = Path(r"M:\AI_Cache\venvs\rip-ai-detector\Scripts\python.exe")
HF_HOME = Path(r"M:\AI_Cache\huggingface")
OUT = ROOT / "diagnostics/ai_style_audit"
SCORES = OUT / f"scores_{PRESET}.jsonl"
FLAGGED = OUT / f"flagged_{PRESET}.csv"
CONTROLS = ROOT / "tools/data/ai_text_controls.json"
REPORT = ROOT / "docs/AI_DETECTOR_REPORT.uk.md"

ENTRY_WORDS = 50              # від цієї довжини рядок оцінюється сам
SHORT_WORDS = 8               # коротші рядки (назви, підписи) детектору нічого не кажуть
CHUNK_WORDS = (70, 220)       # сусідні короткі рядки одного файла
DOC_CHUNK_WORDS = (60, 110)   # кирилиця дає втричі більше токенів на слово
DOC_ROW_WORDS = 90            # довший абзац ділиться за реченнями
MAX_TOKENS = 1024
BATCH_TOKENS = 2048
GPU_MIB = 6656                # стільки відеопам'яті бере прогін; решта лишається системі
SAMPLE = 400
FALSE_POSITIVES = 0.05
TEMPLATE_SHARE = 0.15         # частка повторених трійок слів, від якої текст вважається шаблоном
RELAUNCHED = "RIP_AI_AUDIT_RELAUNCHED"
MACHINE_DOCS = {"AI_DETECTOR_REPORT.uk.md", "LOCAL_RIP_REVIEW.uk.md", "LOCAL_RIP_LOCALISATION_REVIEW.uk.md"}
LIST_ITEM = re.compile(r"(?:[-*+]|\d+[.)])\s+")
CYRILLIC = re.compile(r"[А-Яа-яІіЇїЄєҐґ]")


@dataclass(frozen=True)
class Unit:
    group: str    # мова або docs
    kind: str     # entry, chunk
    source: str   # vanilla, rip, control
    file: str
    line: int
    keys: tuple[str, ...]
    text: str
    owner: str = ""

    @property
    def id(self) -> str:
        return sha256(self.text.encode("utf-8")).hexdigest()[:24]


def chunks(rows, low: int, high: int):
    """Групує сусідні рядки (номер, ключ, текст) у фрагменти від low слів, бажано до high."""
    current, size = [], 0
    for row in rows:
        words = len(row[2].split())
        if size >= low and size + words > high:
            yield current
            current, size = [], 0
        current.append(row)
        size += words
    if size >= low:
        yield current


def loc_units(entries, source: str, generated=frozenset()):
    """Довгі рядки поодинці, короткі фрагментами. Рядки, різні лише числами, беруться раз на мову."""
    by_file = defaultdict(list)
    seen = set()
    for entry in entries:
        text = plain(entry.text)
        words = len(text.split())
        same = entry.language, NUMBER.sub("#", text)
        if words < SHORT_WORDS or same in seen:
            continue
        seen.add(same)
        owner = "генератор" if entry.file in generated else "вручну"
        if words >= ENTRY_WORDS:
            yield Unit(entry.language, "entry", source, entry.file, entry.line, (entry.key,), text, owner)
        else:
            by_file[entry.language, entry.file, owner].append((entry.line, entry.key, text))
    for (language, file, owner), rows in by_file.items():
        for part in chunks(sorted(rows), *CHUNK_WORDS):
            yield Unit(language, "chunk", source, file, part[0][0], tuple(r[1] for r in part),
                       "\n".join(r[2] for r in part), owner)


def doc_rows(text: str):
    """Проза документа: (рядок, "", абзац або пункт списку) без коду, таблиць і заголовків."""
    para, start, code = [], 0, False
    for n, line in enumerate(text.splitlines() + [""], 1):
        line = re.sub(r"^(?:>\s*)+", "", line.strip())
        fence = line.startswith("```")
        item = LIST_ITEM.match(line)
        if para and (not line or fence or item or line[0] in "#|"):
            clean = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", " ".join(para)).replace("`", "").replace("**", "")
            words = clean.split()
            if sum(bool(CYRILLIC.search(word)) for word in words) < len(words) / 2:
                words = []          # переліки хешів, посилань і HTML не є прозою
            pieces = re.split(r"(?<=[.!?;:])\s+", clean) if len(words) > DOC_ROW_WORDS else [clean] * bool(words)
            for piece in pieces:
                part = piece.split()
                for k in range(0, len(part), DOC_ROW_WORDS):
                    yield start, "", " ".join(part[k:k + DOC_ROW_WORDS])
            para = []
        code ^= fence
        if code or fence or not line or line[0] in "#|":
            continue
        start = start if para else n
        para.append(line[item.end():] if item else line)


def doc_units():
    for path in sorted((ROOT / "docs").glob("*.md")):
        if path.name not in MACHINE_DOCS:
            for part in chunks(doc_rows(path.read_text(encoding="utf-8-sig", errors="replace")), *DOC_CHUNK_WORDS):
                yield Unit("docs", "chunk", "rip", path.name, part[0][0], (), "\n".join(r[2] for r in part))


def collect(sample: int):
    """Тексти прогону в порядку черги; для кожної мови слова мода й кількість неперекладених рядків."""
    vanilla, _ = catalogue(VANILLA)
    mod, _ = catalogue(ROOT / "localisation")
    controls = json.loads(CONTROLS.read_text(encoding="utf-8")) if CONTROLS.is_file() else {}
    generated = generator_owned_loc_files()
    english = {key: plain(preferred(copies)[0].text) for (lang, key), copies in mod.items() if lang == "english"}
    units, corpus = [], {}
    for language in LANGUAGES:
        for kind in ("entry", "chunk"):
            pool = [u for u in loc_units((preferred(copies)[0] for (lang, _), copies in vanilla.items()
                                          if lang == language), "vanilla") if u.kind == kind]
            random.Random(42).shuffle(pool)
            units += pool[:sample]
        units += [Unit(language, "entry", "control", CONTROLS.name, n, (c["style"],), plain(c["text"]))
                  for n, c in enumerate(controls.get(language, []), 1)]
        own = [e for e in (preferred(copies)[0] for (lang, _), copies in mod.items() if lang == language)
               if (language, e.key) not in vanilla or preferred(vanilla[language, e.key])[0].text != e.text]
        copied = {e.key for e in own if language != "english" and len(plain(e.text).split()) >= SHORT_WORDS
                  and english.get(e.key) == plain(e.text)}
        corpus[language] = sum(len(plain(e.text).split()) for e in own), len(copied)
        units += loc_units([e for e in own if e.key not in copied], "rip", generated)
    return units + list(doc_units()), corpus


def load_scores(path: Path) -> dict[str, float]:
    scores = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
                scores[row["id"]] = row["score"]
            except (ValueError, KeyError, TypeError):
                continue      # останній рядок міг обірватися разом із прогоном
    return scores


def save(handle, uid: str, score: float) -> None:
    handle.write(json.dumps({"id": uid, "score": round(score, 5)}) + "\n")


def wait_for_gpu(deadline) -> bool:
    while True:
        gpu = query_gpu()
        if "error" in gpu:
            raise SystemExit(f"Відеокарта недоступна: {gpu['error']}")
        if gpu["free_mib"] >= GPU_MIB + 512:
            return True
        if deadline is not None and monotonic() >= deadline:
            print("Час вийшов: відеопам'ять так і не звільнилася.", flush=True)
            return False
        print(f"Чекаю на відеопам'ять: вільно {gpu['free_mib']} МіБ, треба {GPU_MIB + 512} МіБ "
              "(зазвичай її тримає Ollama). Ctrl+C зупиняє.", flush=True)
        sleep(60 if deadline is None else max(1, min(60, deadline - monotonic())))


def score_batch(detector, texts) -> list[float]:
    """Та сама формула ppl / x_ppl, що в Binoculars.compute_score, але без округлення bfloat16."""
    import torch
    batch = detector.tokenizer(texts, return_tensors="pt", padding=True, truncation=True, max_length=MAX_TOKENS,
                               return_token_type_ids=False).to(detector.observer_model.device)
    scores = []
    with torch.inference_mode():
        observer = detector.observer_model(**batch).logits
        performer = detector.performer_model(**batch).logits
        for i, n in enumerate(batch.attention_mask.sum(1).tolist()):
            following = batch.input_ids[i, 1:n]
            ppl = x_ppl = 0.0
            for k in range(0, n, 256):      # словник має 150 тисяч токенів, тож рахуємо частинами
                logp = torch.log_softmax(performer[i, k:min(n, k + 256)].float(), -1)
                target = following[k:k + 256]
                ppl -= float(logp[:len(target)].gather(-1, target[:, None]).sum())
                x_ppl -= float((torch.softmax(observer[i, k:min(n, k + 256)].float(), -1) * logp).sum())
            scores.append((ppl / (n - 1)) / (x_ppl / n))
    return scores


def batches(units, tokens):
    """Пакети в межах однієї групи, від довгих до коротких: так відеопам'ять не дробиться."""
    groups = defaultdict(list)
    for unit in units:
        groups[unit.group, unit.source].append(unit)
    for group in groups.values():
        group.sort(key=lambda u: -tokens[u.id])
        while group:
            count = max(1, min(16, BATCH_TOKENS // tokens[group[0].id]))
            yield group[:count]
            del group[:count]


def score_all(units, deadline) -> bool:
    scores = load_scores(SCORES)
    todo = list({u.id: u for u in units if u.id not in scores}.values())
    print(f"Готово {len({u.id for u in units}) - len(todo)}, лишилося {len(todo)}.", flush=True)
    if not todo:
        return True
    if deadline is not None and monotonic() >= deadline or not wait_for_gpu(deadline):
        return False
    import torch
    import transformers
    transformers.utils.logging.disable_progress_bar()
    torch.cuda.set_per_process_memory_fraction(min(1.0, GPU_MIB * 2**20 / torch.cuda.mem_get_info()[1]))
    detector = load_detector(PRESET)
    tokens = {u.id: min(MAX_TOKENS, len(detector.tokenizer(u.text).input_ids)) for u in todo}
    size = sum(tokens.values())
    started, done, seen, shown = monotonic(), 0, 0, 0.0
    broken = SCORES.is_file() and not SCORES.read_bytes().endswith(b"\n")
    with SCORES.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write("\n" * broken)
        for batch in batches(todo, tokens):
            if deadline is not None and monotonic() >= deadline:
                print("Час вийшов. Та сама команда продовжить із цього місця.", flush=True)
                return False
            for unit, score in zip(batch, score_batch(detector, [u.text for u in batch])):
                save(handle, unit.id, score)
            handle.flush()
            done += len(batch)
            seen += sum(tokens[u.id] for u in batch)
            if monotonic() - shown > 20 or done == len(todo):
                shown = monotonic()
                left = (shown - started) / seen * (size - seen) / 60
                print(f"  {done}/{len(todo)}  {batch[0].group}/{batch[0].source}  ще близько {left:.0f} хв", flush=True)
    return True


def repeat_share(text: str) -> float:
    """Частка повторених трійок слів: рядки за одним шаблоном занижують оцінку самі собою."""
    words = text.lower().split()
    triples = list(zip(words, words[1:], words[2:]))
    return 1 - len(set(triples)) / len(triples) if triples else 0.0


def quantile(values, share: float) -> float:
    ordered = sorted(values)
    return ordered[int(share * (len(ordered) - 1))]


def separation(human, other) -> float:
    """Імовірність, що випадковий текст other має нижчу оцінку, ніж випадковий людський."""
    human = sorted(human)
    return sum((len(human) - bisect_right(human, s)) + (bisect_right(human, s) - bisect_left(human, s)) / 2
               for s in other) / (len(human) * len(other))


def null_range(share: float, sample: int, count: int) -> tuple[float, float]:
    """Де лежала б частка count текстів, якби від sample ванільних вони не відрізнялися (95%)."""
    spread = 1.96 * (share * (1 - share) * (1 / sample + 1 / count)) ** 0.5
    return max(0.0, share - spread), share + spread


def analyse(units, scores):
    groups = defaultdict(list)
    for unit in units:
        if unit.id in scores:
            groups[unit.group, unit.kind, unit.source].append((scores[unit.id], unit))
    expected = Counter((u.group, u.kind, u.source) for u in units)
    rows, flagged = [], []
    for group, kind in [(lang, kind) for lang in LANGUAGES for kind in ("entry", "chunk")]:
        prose = {source: [(s, u) for s, u in groups[group, kind, source] if repeat_share(u.text) <= TEMPLATE_SHARE]
                 for source in ("vanilla", "rip", "control")}
        human, rip = ([s for s, _ in prose[source]] for source in ("vanilla", "rip"))
        row = {"group": group, "kind": kind, "units": len(groups[group, kind, "rip"]), "of": expected[group, kind, "rip"]}
        rows.append(row)
        if len(groups[group, kind, "vanilla"]) < expected[group, kind, "vanilla"]:
            continue
        limit = quantile(human, FALSE_POSITIVES)
        flagged += [(s, u, repeat_share(u.text) > TEMPLATE_SHARE) for s, u in groups[group, kind, "rip"] if s < limit]
        styles = dict.fromkeys(u.keys[0] for _, u in prose["control"])
        control = {style: [s for s, u in prose["control"] if u.keys[0] == style] for style in styles}
        row["control"] = {style: (sum(s < limit for s in found), len(found), separation(human, found))
                          for style, found in control.items()}
        if rip:
            row |= {"limit": limit, "prose": len(rip), "template": row["units"] - len(rip),
                    "flagged": sum(s < limit for s in rip), "chance": null_range(FALSE_POSITIVES, len(human), len(rip)),
                    "separation": separation(human, rip),
                    "noise": 1.96 * ((len(human) + len(rip) + 1) / (12 * len(human) * len(rip))) ** 0.5}
    docs = sorted(groups["docs", "chunk", "rip"], key=lambda x: x[0])
    return rows, sorted(flagged, key=lambda x: (x[2], x[0])), docs, expected["docs", "chunk", "rip"]


def place(unit: Unit) -> str:
    keys = f" `{unit.keys[0]}`" + (f" і ще {len(unit.keys) - 1}" if len(unit.keys) > 1 else "") if unit.keys else ""
    base = "docs/" if unit.group == "docs" else "localisation/"
    return f"[{unit.file}:{unit.line}](../{base}{unit.file}#L{unit.line}){keys}"


def start(unit: Unit) -> str:
    return unit.text[:110].replace("\n", " ").replace("|", "/").replace("<", "&lt;") + "…"


def write_report(units, corpus, scores, top: int) -> None:
    rows, flagged, docs, doc_total = analyse(units, scores)
    names = {"entry": f"рядки від {ENTRY_WORDS} слів", "chunk": "короткі рядки фрагментами"}
    left = len({u.id for u in units if u.id not in scores})
    out = ["# Звіт локального ШІ-детектора (Binoculars)", "",
           "Файл створює `python -B tools/finish_ai_text_audit.py`. "
           f"Пара моделей: `{PRESETS[PRESET]['observer']}` і `{PRESETS[PRESET]['performer']}`, 4-bit. "
           + ("Прогін завершено." if not left else f"Прогін не завершено: лишилося текстів {left}."), "",
           "Оцінка показує, наскільки текст передбачуваний для мовної моделі. Межу взято з ванільної "
           f"локалізації EU4 так, щоб нижче неї лежало {FALSE_POSITIVES:.0%} її текстів. Позначка є підказкою "
           "для читача, а не доказом авторства.", "",
           "## Підсумок за мовами", "",
           "| Мова | Тексти | Перевірено | Шаблонних | Межа | Позначено | Випадково було б | Відмінність від ванілі |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        line = f"| {r['group']} | {names[r['kind']]} | {r['units']} з {r['of']} |"
        if "limit" in r:
            low, high = r["chance"]
            line += (f" {r['template']} | {r['limit']:.3f} | {r['flagged']} з {r['prose']} ({r['flagged'] / r['prose']:.1%}) | "
                     f"{low:.1%}–{high:.1%} | {r['separation']:.2f} (випадково до ±{r['noise']:.2f}) |")
        else:
            line += " – | – | – | – | – |"
        out.append(line)
    out += ["", "- «Випадково було б» – 95-відсотковий діапазон частки для текстів, не відмінних від ванільних. "
            "Серед восьми рядків таблиці один може трохи вийти за нього випадково, тож висновок потребує "
            "виразного перевищення.",
            "- «Відмінність від ванілі» – імовірність, що випадковий текст мода передбачуваніший за випадковий "
            "ванільний. 0,50 означає, що різниці немає; більше – тексти мода передбачуваніші, ближчі до тексту моделі; "
            "менше – навпаки, незвичніші для моделі за ваніль (рідкісні назви, стисла мова).",
            f"- «Шаблонних» – тексти, де повторюється понад {TEMPLATE_SHARE:.0%} трійок слів. Повтор сам може "
            "занижувати оцінку, тому в частки вони не входять; низькі оцінки серед них є в CSV.", "",
            "## Чутливість детектора", ""]
    if any(r.get("control") for r in rows):
        out += ["Контрольні тексти написала модель навмисно (`tools/data/ai_text_controls.json`): `default` без "
                "вказівок щодо стилю, `eu4` у манері гри. Кожен має близько 100 слів і міряється межею для рядків від "
                f"{ENTRY_WORDS} слів; для фрагментів із коротких рядків чутливість не виміряно.", "",
                "| Мова | Стиль контролю | Позначено | Відмінність від ванілі |", "|---|---|---:|---:|"]
        out += [f"| {r['group']} | {style} | {hit} з {total} ({hit / total:.0%}) | {auc:.2f} |"
                for r in rows for style, (hit, total, auc) in r.get("control", {}).items()]
        weak = [r["group"] for r in rows for hit, total, _ in list(r.get("control", {}).values())[:1] if hit < total / 2]
        if weak:
            out += ["", f"**Детектор пропускає більшість завідомо машинних текстів ({', '.join(weak)}).** Мала частка "
                    "позначених у цих мовах не означає, що ШІ-тексту немає."]
    else:
        out.append(f"Чутливість не виміряно: немає оцінених контрольних текстів (`{CONTROLS.relative_to(ROOT).as_posix()}`). "
                   "Без неї мала частка позначених нічого не доводить.")
    words = Counter()
    for unit in units:
        if unit.source == "rip" and unit.id in scores:
            words[unit.group] += len(unit.text.split())
    out += ["", "## Покриття", "", "| Мова | Слів оцінено | Слів у тексті мода | Неперекладених рядків |", "|---|---:|---:|---:|"]
    out += [f"| {lang} | {words[lang]} ({words[lang] / total:.0%}) | {total} | {copied or '–'} |"
            for lang, (total, copied) in corpus.items()]
    out += ["", f"Поза оцінкою лишаються рядки до {SHORT_WORDS} слів, повтори, що різняться лише числами, залишки "
            f"фрагментів до {CHUNK_WORDS[0]} слів і тексти, що збігаються з ваніллю. «Неперекладені» рядки "
            f"(від {SHORT_WORDS} слів) у файлі перекладу дослівно англійські, тому їх оцінено лише раз, англійською.", "",
            "## Позначені тексти", "", "| Оцінка | Мова | Місце | Супровід | Початок тексту |", "|---:|---|---|---|---|"]
    shown = [(s, u) for s, u, template in flagged if not template]
    out += [f"| {s:.3f} | {u.group} | {place(u)} | {u.owner} | {start(u)} |"
            for s, u in shown[:top]]
    out += ["", f"Показано {min(top, len(shown))} з {len(shown)}. Повний список разом із шаблонними рядками: "
            f"`{FLAGGED.relative_to(ROOT).as_posix()}`.", "",
            "## Документи", "",
            f"Перевірено фрагментів: {len(docs)} з {doc_total}, слів: {words['docs']}. Код, таблиці, заголовки й "
            "переліки без українського тексту не оцінюються. Людського зразка українською немає, тому немає й межі та висновку: нижче лише фрагменти "
            "з найнижчими оцінками.", "",
            "| Оцінка | Місце | Початок тексту |", "|---:|---|---|"]
    out += [f"| {s:.3f} | {place(u)} | {start(u)} |" for s, u in docs[:15]]
    REPORT.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    with FLAGGED.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["score", "language", "kind", "template", "file", "line", "owner", "keys", "text"])
        writer.writerows([f"{s:.4f}", u.group, u.kind, "yes" if t else "no", u.file, u.line, u.owner,
                          " ".join(u.keys), u.text] for s, u, t in flagged)
    print(f"Звіт: {REPORT.relative_to(ROOT).as_posix()}; позначені тексти: "
          f"{FLAGGED.relative_to(ROOT).as_posix()}", flush=True)


def print_status(units, scores) -> None:
    done, total = Counter(), Counter()
    for unit in units:
        total[unit.group, unit.source] += 1
        done[unit.group, unit.source] += unit.id in scores
    for (group, source), count in total.items():
        print(f"{group:8} {source:8} {done[group, source]:5} з {count}")


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--status", action="store_true", help="показати стан і вийти")
    cli.add_argument("--max-minutes", type=float, help="зупинитися після цього часу")
    cli.add_argument("--sample-size", type=int, default=SAMPLE, help="ванільних текстів на мову й вид")
    cli.add_argument("--top", type=int, default=60, help="скільки позначених текстів показати у звіті")
    args = cli.parse_args()
    sys.stdout.reconfigure(errors="replace")
    if not args.status and importlib.util.find_spec("torch") is None:
        if os.environ.get(RELAUNCHED) or not VENV_PYTHON.is_file():
            raise SystemExit("Немає готового середовища детектора. Спершу запустіть tools/setup_ai_detector_env.ps1")
        child = subprocess.Popen([str(VENV_PYTHON), "-B", __file__, *sys.argv[1:]], env={**os.environ, RELAUNCHED: "1"})
        signal.signal(signal.SIGINT, signal.SIG_IGN)      # Ctrl+C обробляє дочірній процес
        return child.wait()
    if HF_HOME.is_dir():
        os.environ.setdefault("HF_HOME", str(HF_HOME))
    OUT.mkdir(parents=True, exist_ok=True)
    units, corpus = collect(args.sample_size)
    if args.status:
        print_status(units, load_scores(SCORES))
        return 0
    deadline = None if args.max_minutes is None else monotonic() + args.max_minutes * 60
    lock = scan_lock(OUT)
    try:
        lock.__enter__()
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    try:
        complete = score_all(units, deadline)
    except KeyboardInterrupt:
        print("Зупинено. Та сама команда продовжить із цього місця.")
        complete = False
    write_report(units, corpus, load_scores(SCORES), args.top)
    return 0 if complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
