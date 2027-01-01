"""Внести в локалізацію пропозиції Bonsai, які людина позначила у CSV.

    python -B tools/review_all_rip_localisation.py --report      # вивантажити пропозиції
    (у стовпці apply поставити + біля вдалих і зберегти як CSV UTF-8)
    python -B tools/apply_localisation_proposals.py FILE.csv          # лише показати
    python -B tools/apply_localisation_proposals.py FILE.csv --write  # внести

Непозначені рядки не чіпаються. Рядок пропускається з поясненням, якщо текст у
моді вже змінився, чернетка губить код, змінну чи перенесення рядка, або файл
створює генератор.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import io
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MARKS = {"+", "так", "y", "yes", "1"}
TOKENS = re.compile(r"§.|£\w+£?|\[[^\]]*\]|\$[^$]*\$|\\n")
GENERATED_NAMES = ("church_redesign", "church_eparchies", "diaspora_layout")


def generated(path: Path, data: bytes) -> bool:
    head = data[:300].decode("utf-8-sig", "ignore").lower()
    return "generated" in head or any(name in path.name for name in GENERATED_NAMES)


def refusal(original: str, draft: str) -> str | None:
    if not draft.strip():
        return "порожня чернетка"
    if "\n" in draft or "\r" in draft:
        return "чернетка містить справжнє перенесення рядка"
    if Counter(TOKENS.findall(original)) != Counter(TOKENS.findall(draft)):
        return "чернетка змінює коди, змінні або \\n"
    if draft.count('"') > original.count('"'):
        return "чернетка додає лапки \""
    return None


def find_file(name: str) -> Path | None:
    path = Path(name)
    parts = path.parts
    if "localisation" in parts:
        path = Path(*parts[parts.index("localisation"):])
    for candidate in (ROOT / path, ROOT / "localisation" / path):
        if candidate.is_file():
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--write", action="store_true", help="записати зміни у файли")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        text = args.csv.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        print("Файл не в UTF-8. У Excel збережіть його як «CSV UTF-8».")
        return 1
    header = text.split("\n", 1)[0]
    rows = list(csv.DictReader(io.StringIO(text), delimiter=";" if ";" in header else ","))
    if not rows or "apply" not in rows[0]:
        print("У CSV немає стовпця apply. Вивантажте свіжий звіт командою з --report.")
        return 1
    marked = [row for row in rows if (row["apply"] or "").strip().lower() in MARKS]
    buffers: dict[Path, bytes] = {}
    skipped: list[str] = []
    done = 0
    for row in marked:
        label = f"{row['language']}/{row['key']}"
        path = find_file(row["file"])
        if path is None:
            skipped.append(f"{label}: немає файла {row['file']}")
            continue
        data = buffers.get(path) or path.read_bytes()
        if generated(path, data):
            skipped.append(f"{label}: {path.name} створює генератор, правити треба його джерело")
            continue
        why = refusal(row["original"], row["draft"])
        if why:
            skipped.append(f"{label}: {why}")
            continue
        pattern = (rb"(?m)^([ \t]*" + re.escape(row["key"].encode()) + rb':\d*[ \t]+")'
                   + re.escape(row["original"].encode("utf-8")) + rb'(?=")')
        data, count = re.subn(pattern, lambda m: m[1] + row["draft"].encode("utf-8"), data)
        if count != 1:
            skipped.append(f"{label}: текст у моді вже інший")
            continue
        buffers[path] = data
        done += 1
    for line in skipped:
        print("пропущено", line)
    print(f"Позначено {len(marked)} із {len(rows)}. "
          f"{'Внесено' if args.write else 'Буде внесено'} {done}, пропущено {len(skipped)}, файлів {len(buffers)}.")
    if not args.write:
        print("Нічого не записано. Щоб внести, додайте --write.")
    elif buffers:
        for path, data in buffers.items():
            path.write_bytes(data)
        subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "localisation_replace_layout.py"),
                        "--update-manifest"], cwd=ROOT, check=True)
        print("Перевірте: python -B tests/run_all_tests.py. Скасувати: git restore localisation docs/data")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
