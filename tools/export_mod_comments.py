#!/usr/bin/env python3
"""Збирає ВСІ коментарі мода (усе після `#`) в oktogrkomentari.txt,
розподіляє на ознайомчі / технічні / дизайнерські й ставить 12-бальні оцінки.

Оцінки — евристичні (правила нижче), а не ручне читання 17 тисяч рядків:
  відповідність  — чи згадані в коментарі ідентифікатори/шляхи існують у моді
                   або в ваніллі (EU4_DIR); закоментований код і TODO — нижче;
  доречність     — чи пояснює коментар «чому», а не повторює код; роздільники,
                   надкороткі й повторювані коментарі — нижче;
  реалізація     — чи описує коментар наявну поведінку (так — високо), чи
                   план/заглушку/вимкнене/закоментований код (низько).

Запуск з кореня мода:  python -B tools/export_mod_comments.py [--check]
"""
import collections
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "oktogrkomentari.txt")
DIRS = ["common", "decisions", "events", "history", "interface", "gfx",
        "localisation", "missions", "customizable_localization", "sound"]
EXTS = {".txt", ".yml", ".gui", ".gfx", ".asset", ".lua", ".sfx", ".csv"}
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_]{5,}")
IDENT = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b")
PATH = re.compile(r"\b[\w./-]+\.(?:txt|yml|gui|gfx|py|md|dds|tga|png)\b")


def tracked():
    raw = subprocess.run(["git", "ls-files", "-z", "--"] + DIRS, cwd=ROOT,
                         capture_output=True).stdout.split(b"\0")
    return [r.decode("utf-8") for r in raw if r]


def read(path):
    data = open(path, "rb").read()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def split_comment(line, yml):
    if "#" not in line:
        return None
    if yml:  # у yml коментар лише рядок, що починається з #
        s = line.lstrip()
        return s if s.startswith("#") else None
    quoted = False
    for k, ch in enumerate(line):
        if ch == '"':
            quoted = not quoted
        elif ch == "#" and not quoted:
            return line[k:]
    return None


def strip_comment(line, yml):
    c = split_comment(line, yml)
    return line if c is None else line[: len(line) - len(c)]


def collect():
    comments, own_tokens, own_text = [], set(), []
    for p in tracked():
        ext = os.path.splitext(p)[1].lower()
        if ext not in EXTS:
            continue
        yml = ext == ".yml"
        for n, line in enumerate(read(os.path.join(ROOT, p)).split("\n"), 1):
            line = line.rstrip("\r")
            c = split_comment(line, yml)
            body = strip_comment(line, yml)
            own_tokens.update(TOKEN.findall(body))
            if c is None:
                continue
            c = c.strip()
            if c.lstrip("#").strip() == "" and not set(c) <= {"#"}:
                continue
            if c == "":
                continue
            comments.append((p, n, c, body.strip() != ""))
    return comments, own_tokens


def vanilla_tokens():
    d = os.environ.get("EU4_DIR")
    cands = [d] if d else []
    cands += [r"D:\Programs Files(x86)\Steam\steamapps\common\Europa Universalis IV"]
    for base in cands:
        if base and os.path.isdir(base):
            toks = set()
            for sub in ("common", "events", "decisions", "missions", "interface",
                        "localisation", "history", "gfx", "map"):
                for dp, _, fs in os.walk(os.path.join(base, sub)):
                    for f in fs:
                        if os.path.splitext(f)[1].lower() in EXTS | {".csv"}:
                            try:
                                toks.update(TOKEN.findall(read(os.path.join(dp, f))))
                            except OSError:
                                pass
            return toks
    return None


CODE = re.compile(r"^#+\s*[\w.:@\"'\[\]-]+\s*(=|<|>)\s*[\w\"{.-]|^#+\s*[}{]\s*$|^#\s*\w+\s*=\s*\{")
SEP = re.compile(r"^#+[\s#=\-_*~.]*$|^#+\s*[=\-_*~]{3,}")
TODO = re.compile(r"(?i)\b(todo|fixme|xxx|hack|wip|placeholder|stub|not yet|поки що|заглушк|плану|буде додано)\b")
OFF = re.compile(r"(?i)\b(disabled|removed|deprecated|legacy|unused|obsolete|вимкнен|прибрано|видалено|застар)\b")
WHY = re.compile(r"(?i)\b(because|so that|since|otherwise|must|never|trap|engine|eu4|vanilla|bug|"
                 r"щоб|тому|інакше|рушій|ваніл|не можна|мусить|пастк|помилк)\b")
TECH = re.compile(r"(?i)\b(scope|root|from|prev|this|trigger|effect|on_action|modifier|scripted|flag|"
                  r"event|loop|limit|and|or|not|nor|key|id|bom|utf|generator|generated|check|test|"
                  r"override|overrid|file|define|gui|gfx|sprite|texture|frame|icon|tier|"
                  r"тригер|ефект|область|прапорець|ключ|перекри|генерат|перевірк|файл|спрайт|іконк)\b")
DESIGN = re.compile(r"(?i)\b(histor|design|balance|player|ai\b|gameplay|flavou?r|reward|cost|"
                    r"mission|decision|reform|estate|path|lore|represent|realm|historically|"
                    r"1[0-9]{3}|баланс|гравець|гравц|історич|задум|нагород|ціна|місі|рішенн|реформ|"
                    r"шлях|династ|гетьман|князівств)\b")


def categorise(c, path, has_code):
    t = c.lstrip("#").strip()
    words = len(t.split())
    if SEP.match(c) or t == "":
        return "ознайомчі"
    if CODE.match(c):
        return "технічні"
    tech, des = len(TECH.findall(t)), len(DESIGN.findall(t))
    if tech and tech >= des:
        return "технічні"
    if des:
        return "дизайнерські"
    if words <= 4 or path.startswith(("localisation", "sound")):
        return "ознайомчі"
    if path.startswith(("history", "decisions", "missions", "events")):
        return "дизайнерські"
    return "ознайомчі" if words < 9 else "технічні"


def clamp(x):
    return max(1, min(12, round(x)))


def rate(c, path, dupes, known):
    t = c.lstrip("#").strip()
    words = len(t.split())
    is_sep = bool(SEP.match(c)) or t == ""
    is_code = bool(CODE.match(c))
    # відповідність
    resp = 9
    if is_code:
        resp = 4
    elif is_sep:
        resp = 8
    else:
        ids = [i for i in IDENT.findall(t) if len(i) > 7]
        paths = [p for p in PATH.findall(t) if "/" in p]
        miss = [i for i in ids if not known(i)]
        pmiss = [p for p in paths if not os.path.exists(os.path.join(ROOT, p))]
        if ids or paths:
            bad = len(miss) + len(pmiss)
            resp = 11 if bad == 0 else (7 if bad < len(ids) + len(paths) else 4)
        if TODO.search(t):
            resp = min(resp, 6)
    # доречність
    rel = 8
    if is_sep:
        rel = 5
    elif is_code:
        rel = 3
    elif words < 3:
        rel = 4
    elif WHY.search(t):
        rel = 11 if words >= 8 else 9
    elif words >= 8:
        rel = 8
    else:
        rel = 6
    if dupes.get(t, 0) > 5 and not is_sep:
        rel = min(rel, 4)
    # реалізація
    impl = 10
    if is_code:
        impl = 2
    elif is_sep:
        impl = 9
    elif TODO.search(t):
        impl = 4
    elif OFF.search(t):
        impl = 5
    return clamp(resp), clamp(rel), clamp(impl)


def main():
    comments, own = collect()
    van = vanilla_tokens()
    known = lambda i: i in own or i.title().replace("_", "") in own or (van is not None and i in van)
    dupes = collections.Counter(c.lstrip("#").strip() for _, _, c, _ in comments)
    rows = []
    for p, n, c, has_code in comments:
        cat = categorise(c, p, has_code)
        rows.append((p, n, cat, rate(c, p, dupes, known), c))
    stat = collections.defaultdict(lambda: [0, 0, 0, 0])
    area = collections.defaultdict(lambda: [0, 0, 0, 0])
    for p, n, cat, (a, b, d), c in rows:
        for st, key in ((stat, cat), (area, p.split("/")[0])):
            s = st[key]
            s[0] += 1
            s[1] += a
            s[2] += b
            s[3] += d
    # зберегти ручний розділ А (коментарі аудиту), якщо він є
    manual = ""
    if os.path.exists(OUT):
        old = read(OUT)
        m = old.find("ЧАСТИНА А")
        if m >= 0:
            end = old.find("ЧАСТИНА Б")
            manual = old[m: end if end > 0 else len(old)].rstrip() + "\n\n"
    lines = []
    lines.append("Коментарі мода RIP — повний витяг")
    lines.append("Згенеровано: tools/export_mod_comments.py (не правити вручну розділ Б)")
    lines.append("Коментар = усе після # у файлах " + ", ".join(DIRS) +
                 " (у .yml — лише рядки, що починаються з #).")
    lines.append("Оцінки 1–12: В = відповідність, Д = доречність, Р = стан реалізації. Евристичні.")
    lines.append("Усього коментарів: %d" % len(rows))
    lines.append("")
    lines.append("ПІДСУМОК ЗА КАТЕГОРІЯМИ (кількість · середні В/Д/Р)")
    for k in ("ознайомчі", "технічні", "дизайнерські"):
        s = stat[k]
        lines.append("  %-13s %6d · %.1f / %.1f / %.1f" % (k, s[0], s[1] / max(s[0], 1), s[2] / max(s[0], 1), s[3] / max(s[0], 1)))
    lines.append("ПІДСУМОК ЗА ТЕКАМИ")
    for k, s in sorted(area.items(), key=lambda kv: -kv[1][0]):
        lines.append("  %-27s %6d · %.1f / %.1f / %.1f" % (k, s[0], s[1] / s[0], s[2] / s[0], s[3] / s[0]))
    lines.append("")
    if manual:
        lines.append(manual.rstrip())
        lines.append("")
    lines.append("ЧАСТИНА Б. УСІ КОМЕНТАРІ З ФАЙЛІВ МОДА")
    lines.append("формат: файл:рядок | категорія | В/Д/Р | текст")
    for p, n, cat, (a, b, d), c in rows:
        lines.append("%s:%d | %s | %d/%d/%d | %s" % (p, n, cat, a, b, d, c))
    text = "\n".join(lines) + "\n"
    if "--check" in sys.argv:
        cur = read(OUT) if os.path.exists(OUT) else ""
        print("OK" if cur == text else "STALE")
        sys.exit(0 if cur == text else 1)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("comments:", len(rows), "vanilla index:", "yes" if van else "NO")
    for k in ("ознайомчі", "технічні", "дизайнерські"):
        print(k, stat[k][0])


if __name__ == "__main__":
    main()
