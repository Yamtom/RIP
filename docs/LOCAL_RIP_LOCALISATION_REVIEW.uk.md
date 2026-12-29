# Перевірка та редактура локалізації RIP

`tools/audit_eu4_loc.py` зіставляє тексти RIP із ванільною локалізацією EU4. Для семантичного порівняння використовує BGE-M3, для чернеток редагування — Bonsai 2. Програма записує результати в `diagnostics/local_review/`. Затверджені чернетки переносяться у файли локалізації вручну.

## Запуск у Windows PowerShell

Відкрийте Ollama з меню «Пуск» і залиште її запущеною. Перший блок перевіряє модель на тому самому локальному сервері, до якого звертається скрипт.

```powershell
Set-Location -LiteralPath 'D:/Users/Yamtom/Documents/Paradox Interactive/Europa Universalis IV/mod/RIP'
$ripPython = 'M:/AI_Cache/cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$ollama = Join-Path $env:LOCALAPPDATA 'Programs/Ollama/ollama.exe'
$env:OLLAMA_HOST = 'http://127.0.0.1:11434'
Invoke-RestMethod "$env:OLLAMA_HOST/api/version" -TimeoutSec 5 -ErrorAction Stop
& $ollama list
```

Для порівняння змісту потрібна `bge-m3:latest`. Якщо список порожній або скрипт показує `HTTP 404: model 'bge-m3' not found`, завантажте модель та перевірте, що вона з’явилася у списку.

```powershell
& $ollama pull bge-m3:latest
& $ollama list
& $ripPython -B .\tools\audit_eu4_loc.py --model bge-m3:latest
```

Для стильової чернетки додатково потрібна `bonsai-2:27b`. Огляд одного ключа пропускає обчислення ембеддінгів.

```powershell
& $ollama pull bonsai-2:27b
& $ripPython -B .\tools\audit_eu4_loc.py --style-key rip_tur_danube.3.d --language english
```

## Пакет чернеток за ванільним стилем

Перший виклик формує список стилістичних розбіжностей локально без Ollama. Другий бере до 20 англійських рядків із цього списку та пропонує редактуру. Рядки, якими керують генератори, пропускаються.

```powershell
& $ripPython -B .\tools\train_vanilla_style.py
& $ripPython -B .\tools\audit_eu4_loc.py --from-outliers .\diagnostics\style_model\rip_style_outliers.csv --language english --style-limit 20
```

## Як читати звіти

Аудит локалізації бере встановлену ваніль з `D:/Programs Files(x86)/Steam/steamapps/common/Europa Universalis IV/localisation`. `--vanilla` і `--mod` перевизначають шляхи. Порівняння йде за парою «мова + ключ», з пріоритетом `replace/`. Якщо однакова пріоритетність лишає різні тексти, CSV позначає неоднозначність. Нові ключі RIP окремо мають `rip_only`. Ідентичні тексти рахуються у зведенні JSON. Cosine використовується для сортування смислових відмінностей. Окремі поля фіксують змінні, іконки, колірні теги й переноси, які відрізняються від ванільного тексту. Ці відмінності можуть бути потрібні ігровому опису. [BAAI BGE-M3 в Ollama](https://ollama.com/library/bge-m3) · [Пакетний API ембеддінгів](https://docs.ollama.com/api/embed)

`--cpu` залишає GPU вільною для рев’ю коду. `--style-limit N` готує до N чернеток для змінених ключів після семантичного порівняння. `--style-key` аналізує один ключ і для власного тексту RIP добирає ванільний еталон тієї ж мови й типу. Стильова чернетка проходить перевірку змінних, форматування та чисел щодо оригіналу RIP. CSV призначений для редагування людиною.

Пілот на `rip_tur_danube.3.d` підібрав англійський `flavor_tur.209.d`. Модель визнала різницю контекстів і залишила короткий опис RIP дослівно. Спільний тег і тип ігрового тексту допомагають добрати еталон, а відповідність конкретної сцени перевіряється під час редактури.

[Посібник із перевірки коду](LOCAL_RIP_REVIEW.uk.md)
