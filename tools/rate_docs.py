#!/usr/bin/env python3
"""Класифікує docs/*.md (ознайомчі / технічні / дизайнерські) і ставить
евристичні 12-бальні оцінки; пише docs/COMMENTS_AND_DOCS_RATING_20261206.uk.md.
Запуск з кореня мода: python -B tools/rate_docs.py"""
import glob, os, re, subprocess, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
docs = sorted(glob.glob('docs/*.md'))
text = {p: open(p, encoding='utf-8-sig', errors='replace').read() for p in docs}
tests_refs = subprocess.run(['git', 'grep', '-h', '-o', '-E', r'[A-Za-z0-9_]+\.(uk\.)?md', '--', 'tests', 'tools', '.github', 'CLAUDE.md', 'AGENTS.md'],
                            capture_output=True, text=True, encoding='utf-8').stdout.split()
tests_refs = set(tests_refs)
TECH = r'AUDIT|TEST|CHECK|VERIFICATION|ERRORS|CRASH|MIGRATION|LAYOUT|TECHNICAL|TRIAGE|ORPHAN|HIDDEN_EVENT|PROTOCOL|LIVE_QA|MANUAL_QA|STYLE|SKILL|HANDOFF|REVIEW_2026|VANILLA_COMPARISON|MANIFEST|ROOT'
INFO = r'README|QUICKREF|HISTORICAL_PROCESSES|HISTORY\.md|_HISTORY|GLOSSARY|LISTING|PROVINCE_NAMES|CONTEXT|INTEGRATION|GUIDE|ATLAS|WEST_UKRAINE|_PATHS|PATHS_QUICKREF|VOL_PATHS|TIMELINE|HANDOFF'
def cat(n):
    u = n.upper()
    if re.search(r'VANILLA_COMPARISON|AUDIT|ERRORS|CRASH|MIGRATION|TECHNICAL|TRIAGE|ORPHAN|HIDDEN_EVENT|PROTOCOL|LIVE_QA|MANUAL_QA|VERIFICATION|LOCALISATION_REPLACE|SKILL|CHECK|MANIFEST|EXTRACTION|LAYOUT_STATUS|SCRIPT', u): return 'технічні'
    if re.search(r'README|QUICKREF|HISTORICAL_PROCESSES|GLOSSARY|LISTING|PROVINCE_NAMES|CONTEXT|ATLAS|WEST_UKRAINE|PATHS|TIMELINE|HANDOFF|CANONICAL|OLD_MOD|CORE_RUTHENIA|WINDOW_GUIDE|IMPLEMENTATION', u): return 'ознайомчі'
    return 'дизайнерські'
rows = []
for p in docs:
    t = text[p]; n = os.path.basename(p)
    lines = t.count('\n') + 1
    title = next((l[2:].strip() for l in t.splitlines() if l.startswith('# ')), n)
    inb = sum(1 for q, x in text.items() if q != p and n in x)
    date = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', p], capture_output=True, text=True).stdout.strip()
    op = len(re.findall(r'(?i)\bвідкрит(?:е|і|ий|а)\s+(?:питання|проблем|перевірк)|не перевіре|TODO|чекає|потребує перевірк|pending', t))
    dn = len(re.findall(r'(?i)виправлено|закрито|виконано|зроблено|пройдено|реалізовано|перевірено', t))
    stale = bool(re.search(r'(?i)застар|історичний зріз|superseded', t))
    dup = n in ('NARRATIVE_AND_LOCALISATION_REVIEW_20261127.uk.md',)
    # відповідність: звʼязок із тестами/кодом, свіжість, застарілість
    # An old commit date alone does not establish a factual mismatch.
    a = 8 + (1 if n in tests_refs else 0) + (1 if date >= '2026-11-25' else 0) - (1 if stale else 0)
    # доречність: на нього посилаються, свіжість, дублікати
    b = 6 + min(inb, 4) * 0.8 + (1 if n in tests_refs else 0) + (1 if date >= '2026-11-25' else 0) - (3 if dup else 0) - (1 if lines < 30 else 0)
    # реалізація: частка закритого серед відкритого
    c = 7 + (3 * dn / (dn + op) - 1.5 if dn + op else 0) - (1 if op > 5 else 0)
    cl = lambda x: max(1, min(12, round(x)))
    rows.append((cat(n), n, title[:70], lines, date, cl(a), cl(b), cl(c)))
out = ['# Розподіл і оцінка коментарів та документів RIP', '',
       'Створено: 6 грудня 2026 · генератор `tools/rate_docs.py`, коментарі — `tools/export_mod_comments.py`.', '',
       '## Як читати оцінки', '',
       'Шкала 1–12: **В** — відповідність коду й іншим документам, **Д** — доречність (чи потрібен і чи на нього посилаються), '
       '**Р** — оцінка за текстовими ознаками стану робіт. Формула враховує посилання, дату коміту '
       'та маркери на кшталт «виправлено» і «чекає». '
       f'Автоматичний звіт охоплює {len(rows)} документів. Стан механіки та її поведінку в EU4 підтверджують код і результати перевірок. '
       'Оцінки 1–4 і 11–12 варто перевіряти людиною.', '']
by = collections.defaultdict(list)
for r in rows: by[r[0]].append(r)
out += ['## Підсумок за категоріями', '', '| Категорія | Документів | В | Д | Р |', '|---|---|---|---|---|']
for k in ('ознайомчі', 'технічні', 'дизайнерські'):
    v = by[k]; out.append('| %s | %d | %.1f | %.1f | %.1f |' % (k, len(v), *(sum(x[i] for x in v) / len(v) for i in (5, 6, 7))))
for k in ('ознайомчі', 'технічні', 'дизайнерські'):
    out += ['', '## Документи: %s' % k, '', '| Файл | Рядків | Змінено | В | Д | Р |', '|---|---|---|---|---|---|']
    for r in sorted(by[k], key=lambda x: x[1]):
        out.append('| `%s` | %d | %s | %d | %d | %d |' % (r[1], r[3], r[4], r[5], r[6], r[7]))
open('docs/COMMENTS_AND_DOCS_RATING_20261206.uk.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
for k in by: print(k, len(by[k]))
