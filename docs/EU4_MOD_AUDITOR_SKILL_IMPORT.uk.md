# Як підключити `eu4-mod-auditor` у новому чаті

Спеціалізований skill збережено безпосередньо в репозиторії RIP за адресою:

[`.agents/skills/eu4-mod-auditor/`](../.agents/skills/eu4-mod-auditor/SKILL.md)

Поточний склад каталогу в репозиторії:
- [`SKILL.md`](../.agents/skills/eu4-mod-auditor/SKILL.md) — інструкція аудиту,
  виправлення й верифікації EU4/Clausewitz-модів (події, місії, рішення, CB,
  претензії, області дії, province IDs, локалізація, документація та межа
  runtime-доказів);
- [`references/clausewitz-semantics.md`](../.agents/skills/eu4-mod-auditor/references/clausewitz-semantics.md);
- [`references/rip-project-map.md`](../.agents/skills/eu4-mod-auditor/references/rip-project-map.md);
- [`references/verification-playbook.md`](../.agents/skills/eu4-mod-auditor/references/verification-playbook.md).

Обов'язковий проєктний поріг кодування й фігурних дужок для всіх агентів, незалежно
від способу виклику skill, визначено в [`AGENTS.md`](../AGENTS.md)
(`python -B tests/check_file_encoding.py`, `python -B tests/check_clausewitz_braces.py`,
а також локальний хук `.githooks/pre-commit`).

---

## Варіант 1 — автоматичне відкриття в Antigravity IDE / workspace-агентах

Агентні середовища з підтримкою `.agents/skills/` (зокрема Antigravity IDE), відкриті
в корені RIP, бачать [`.agents/skills/eu4-mod-auditor/SKILL.md`](../.agents/skills/eu4-mod-auditor/SKILL.md)
автоматично без копіювання файлів у профіль користувача та без синтаксису `$eu4-mod-auditor`.
Коли завдання стосується аудиту, ремонту або верифікації систем мода RIP, агент
повинен прочитати цей `SKILL.md` перед початком правок.

## Варіант 2 — новий чат Codex CLI у цьому репозиторії

1. Відкрийте новий Codex-чат із робочою директорією в корені RIP або будь-якій
   вкладеній папці цього Git-репозиторію.
2. Переконайтеся, що `eu4-mod-auditor` доступний у цьому чаті, і викличте його явно:

   `$eu4-mod-auditor перевір [назва системи або файли] і виправ знайдені дефекти`

Якщо skill не з'явився у списку, перезапустіть Codex і перевірте командою
`/skills` або введіть `$eu4-mod-auditor`.

## Варіант 3 — зробити skill глобальним для Codex на Windows

Для роботи з кількома окремими модами скопіюйте skill у каталог профілю `$HOME/.agents/skills`.
Копія в RIP залишається джерелом оновлень; команда нижче перевіряє структуру
папки й зупиняється, якщо глобальна копія вже існує:

```powershell
$repoRoot = git rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) { throw "Запустіть команду з каталогу репозиторію RIP" }
$source = Join-Path $repoRoot ".agents/skills/eu4-mod-auditor"
if (-not (Test-Path -LiteralPath (Join-Path $source "SKILL.md") -PathType Leaf) -or
    -not (Test-Path -LiteralPath (Join-Path $source "references") -PathType Container)) {
    throw "У копії RIP бракує SKILL.md або references"
}
$targetRoot = Join-Path $HOME ".agents\skills"
$target = Join-Path $targetRoot "eu4-mod-auditor"
if (Test-Path -LiteralPath $target) { throw "Глобальна копія вже існує за адресою $target" }
New-Item -ItemType Directory -Force -Path $targetRoot -ErrorAction Stop | Out-Null
Copy-Item -Recurse -LiteralPath $source -Destination $target -ErrorAction Stop
```

Після оновлення skill у RIP звіряйте глобальну копію в `$HOME/.agents/skills/eu4-mod-auditor`
з копією репозиторію та переносіть зміни вручну.

## Варіант 4 — перенесення на інший комп'ютер

1. Заархівуйте папку `.agents/skills/eu4-mod-auditor` разом з усіма файлами в `references/`.
2. На іншому комп'ютері розпакуйте її як `$HOME/.agents/skills/eu4-mod-auditor/`.
3. Переконайтеся, що головний файл лежить саме за адресою `$HOME/.agents/skills/eu4-mod-auditor/SKILL.md`.
4. Перезапустіть агентний клієнт (Codex / IDE) та викличте skill.

## Приклади запитів (Codex або звичайний чат без префікса `$`)

```text
$eu4-mod-auditor перевір, чи повністю реалізована Ottoman reaction, і якщо ні — заверши та протестуй.
```

```text
$eu4-mod-auditor зроби read-only аудит KIE/KRU claim pacing; нічого не змінюй.
```

```text
$eu4-mod-auditor перевір Border/Qasim event chains, province IDs, CB semantics і синхронність документації.
```

```text
$eu4-mod-auditor виконай startup smoke, але не називай його observer run і збережи шлях до артефактів.
```

Довідка OpenAI щодо формату skills: <https://learn.chatgpt.com/docs/build-skills>
