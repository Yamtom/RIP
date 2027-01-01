# Перевірка та гуманізація коду RIP

`tools/rip_local_review.py` перевіряє Clausewitz, інтерфейс і локалізацію через Ollama на `127.0.0.1:11434`. Достатньо Python 3.10+. Звіти та патчі зберігаються в `diagnostics/local_review/`. Відсоток авторства ШІ з тексту коду встановити неможливо. Модель пропонує виправлення з прив’язкою до рядків. Для підтверджених спрощень скрипт уміє записати зміни безпосередньо у файли мода.

## Після перерви в живленні

Відкрийте Ollama. Цю команду можна виконати окремо в новому PowerShell з будь-якого каталогу на цьому ПК.

```powershell
& 'M:/AI_Cache/cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B -u 'D:/Users/Yamtom/Documents/Paradox Interactive/Europa Universalis IV/mod/RIP/tools/rip_local_review.py' --finish
```

`--finish` готує план спрощень, читає попередні звіти та SQLite й починає з невиконаних TXT. Далі обробляє GUI, GFX і локалізацію. Часового ліміту на пакет немає. Для перевірки залишку в іншому вікні замініть `--finish` на `--status`. Блокування процесу звільняється при завершенні програми. Не видаляйте SQLite та старі звіти.

Для нових запитів модель вибирає номер рядка, а цитату підставляє програма з файла. За контексту від 8192 два сусідні відсутні фрагменти можуть піти одним запитом. У базі лишається окремий результат для кожного. Невдала відповідь не підтверджує огляд. Наприкінці програма ще раз бере неповні файли з кешу. Якщо сервер недоступний або два запити поспіль перевищили час очікування, перевірте Ollama і повторіть команду. Зміна файла потребує огляду його нової версії.

## Як внести зміни коду

1. Після підготовки PowerShell нижче виконайте `& $ripPython -B .\tools\rip_local_review.py --code-plan`. Цей запуск працює без моделі. Перегляньте надруковані ID, шляхи, рядки й файл `code_*.diff`. У `code_*.log` записано відповідність ID та правил.
2. Перевірте пропозиції за визначеннями й викликами. Для застосування виконайте `& $ripPython -B .\tools\rip_local_review.py --apply-confirmed ID1 ID2`, замінивши ID1 і ID2 вибраними значеннями. Застарілий або невідомий ID зупиняє застосування до запису. Скрипт повторно обчислює зміни з поточних джерел. Кожний файл замінюється окремо зі збереженням закінчень рядків. Журнал містить SHA-256 до та після запису. Git-індекс залишається у попередньому стані.
3. Перегляньте `git diff`, запустіть `& $ripPython -B tests/check_file_encoding.py`, `& $ripPython -B tests/check_clausewitz_braces.py` і тести зміненої механіки.

Правила перевіряють одиночні й вкладені `OR` із перевірками реформ та дублікати союзів, уже врахованих у спільному тригері. У рішеннях та подіях програма також бере з SQLite рядки, на які вказала модель у цій версії файла. Для повторюваних умов відбору провінцій вона шукає єдиний спільний тригер із тотожним вмістом. Коли такого тригера немає, його спочатку потрібно визначити й перевірити окремо. Після цього повторіть `--code-plan`. Модель не передає виконуваний текст до запису.

План пропускає перекриття з маніфесту та файли з позначкою генерації на початку. Для решти пропозицій моделі потрібні окремі перевірки й правки джерела. Згенеровані файли змінюють через генератор. `--comment-patch` готує тільки чернетку коментарів. `--audit-patches` показує окремо стан чернеток і контрольні суми файлів після застосування коду. Позначка `confirmed` означає збіг поточних байтів з останнім записом програми. Після подальшого редагування з’явиться `changed`.

## Підготовка PowerShell

Відкрийте Ollama з меню «Пуск» і залиште її запущеною. Виконайте цей блок у PowerShell, навіть якщо запрошення починається з `C:\Windows\System32`.

```powershell
Set-Location -LiteralPath 'D:/Users/Yamtom/Documents/Paradox Interactive/Europa Universalis IV/mod/RIP'
$ripPython = 'M:/AI_Cache/cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$ollama = Join-Path $env:LOCALAPPDATA 'Programs/Ollama/ollama.exe'
$env:OLLAMA_HOST = 'http://127.0.0.1:11434'
Invoke-RestMethod ($env:OLLAMA_HOST + '/api/version') -TimeoutSec 5 -ErrorAction Stop
& $ollama list
```

Якщо `bonsai-2:27b` відсутня у списку, завантажте її на цей самий сервер. Дочекайтеся `success`, а потім перевірте `--doctor`.

```powershell
& $ollama pull bonsai-2:27b
& $ripPython -B .\tools\rip_local_review.py --doctor
```

## Вибір файлів і режиму

Кожен рядок запускає окрему перевірку. Почніть з плану або одного файла.

```powershell
& $ripPython -B .\tools\rip_local_review.py --plan
& $ripPython -B .\tools\rip_local_review.py events/RIP_TUR_DanubeCampaigns.txt
& $ripPython -B .\tools\rip_local_review.py --static-only
& $ripPython -B .\tools\rip_local_review.py --static --comment-patch
& $ripPython -B .\tools\rip_local_review.py --all --plan
```

Без аргументів програма бере поточні версії файлів, змінених відносно `HEAD`, та нові файли, які Git бачить без ignore. `--all` обходить підтримувані каталоги цілком. `--static-only` запускає перевірки кодування, дужок і скриптового шару без Ollama. `--static` додає їх до звіту рев’ю. Великі файли передаються фрагментами з перекриттям. Звіт позначає незавершені файли, якщо сервер повернув помилку, цитату не вдалось підтвердити або рядок задовгий.

`--comment-patch` готує окремий `.diff` із запропонованими замінами повних рядків коментарів у UTF-8 TXT, GUI та GFX. Суперечливі заміни, службові позначки й посилання відсіюються. Перегляньте diff і перевірте застосовність через `git apply --check`. Програма не застосовує патч.

Початковий профіль для підтвердженої RTX 3060 12 ГБ використовує `bonsai-2:27b` із контекстом 8192. Ollama вказує 8,3 ГБ пакета моделі. Витрати під контекст і частку GPU перевіряйте під час роботи через `ollama ps`. Профіль із `--context 16384` варто порівняти на тих самих файлах. Для карти на 8 ГБ почніть з `--model bonsai-2:9b --context 8192`, якщо встановили цей тег. [Теги Bonsai 2](https://ollama.com/library/bonsai-2/tags) · [Контекст і GPU в Ollama](https://docs.ollama.com/context-length) · [Встановлення на Windows](https://docs.ollama.com/windows)

Пілот на Windows з Ollama 0.40.24 показав `100% GPU` при контексті 8192. Холодний запит вихідного профілю вичерпав 240 секунд. Після підняття ліміту до 360 секунд і скорочення максимальної відповіді повторний запит повернув звіт та diff, що пройшов `git apply --check`. Пропозицію моделі залишили у звіті. Коментар у коді пояснює, навіщо угода перевіряє зміну стану між відкриттям події та відповіддю, тому його скорочення потребує рішення автора.

## Повний прогін

```powershell
& $ripPython -B .\tools\rip_local_review.py --all --static --comment-patch
```

Повний прогін записує лічильник завершених і неповних файлів у Markdown після кожного файла. Чернетка diff дописується в міру появи пропозицій. Висновки про механіку та навіть дослівні цитати потребують перегляду. Багатогодинний запуск може побачити паралельні правки робочого дерева, тому перед застосуванням diff перевірте поточну версію файлів.

`WinError 10061` означає, що програма не змогла під’єднатися до Ollama. Звіт і diff до моменту зупинки зберігаються. Відкрийте Ollama, виконайте перевірку API й `--doctor`, а тоді продовжте зі збереженого звіту.

## Продовження після переривання

```powershell
& $ripPython -B .\tools\rip_local_review.py --status
& $ripPython -B .\tools\rip_local_review.py --resume --max-minutes 15 --comment-patch
& $ripPython -B .\tools\rip_local_review.py --audit-patches
```

`--status` рахує завершені та решту файлів за всіма збереженими звітами без запуску Ollama. `--resume` автоматично підхоплює звіти з `diagnostics/local_review/`. Щоб оглянути список файлів перед запуском, виконайте `--resume --plan`. Для вибору конкретного старого звіту доступний `--resume-report`.

`--max-minutes 15` обмежує час пакета й зменшує тайм-аут поточного запиту до часу, який залишився. `--max-files 20` додатково обмежує кількість файлів. Продовження дає пріоритет файлам без спроби та файлам, яких довше не торкалися. Серед них спочатку йдуть коротші. Два тайм-аути поспіль завершують пакет зі збереженням попередніх результатів. Для огляду одного проблемного файла передайте його шлях разом із `--resume`.

Для коротких запусків аудиту коду використовуйте `--finish --max-minutes 10`. Цей режим повторно використовує той самий кеш SQLite, групує запити до Ollama й пропускає завершені незмінені файли. Після відключення запустіть ту саму команду. `--status` покаже залишок для всього репозиторію.

`--audit-patches` перевіряє збережені diff у прямому і зворотному напрямках без застосування та без Ollama. Прямий `git apply --check` підтверджує застосовність чернетки. Успішна перевірка лише у зворотному напрямку означає, що вміст патча вже відповідає файлам. Якщо обидві перевірки дають однаковий результат, перевірте патч вручну.

Повністю перевірені файли пропускаються, якщо їхній вміст збігається за SHA-256. Для давніх звітів без контрольних сум програма порівнює час зміни файла з початком прогону. Неповні файли відновлюються з SQLite-бази `diagnostics/local_review/review_checkpoints.sqlite3`. Програма записує кожну перевірену відповідь окремою транзакцією. Після переривання повторно використовуються збережені фрагменти для того самого вмісту, моделі й контексту. Запит, на який Ollama ще не відповіла, доведеться повторити. Звіт і diff кожного запуску зберігаються окремо.

## Висновки перевірки 26 грудня 2026 року

З перших шести чернеток схвалено 4 зі 186 замін коментарів. Дві наступні чернетки відхилено. Серед них пропозиція про верхівські князівства повторювала сусіднє речення, а скорочення підказки для Ужгорода прибирало пояснення історичного ID. Поточне покриття показує `--status`.

Перший план правок коду дав шість перевірених змін. У трьох місіях Запорожжя спільні тригери вже охоплювали ті самі союзи. У доступності канцелярії та реєстру були зайві рівні `OR`. План застосовано через `--apply-confirmed`. Окремо оновлено джерело подільських варіантів наказів і спільний провінційний ефект у `rip_rus_reckoning.2`. Коли обидва міста належать державі, першим лишається Київ. Об’єднання умов володіння у простий `OR` втратило б цей пріоритет.

Ще два плани за новими знахідками моделі дали одну парну правку для відновлення церковної угоди та сім замін спільної умови в чернігівських подіях. Після застосування перевірено однаковий відбір під час доступу й вибору парафії, межу в 3650 днів, обидва варіанти кожної з трьох чернігівських подій та вимогу двох осідків для воєводства.

## Повторна оцінка перекриттів зі списку ревізії

| Перекриття | Вирок після перевірки |
| --- | --- |
| `00_diplomatic_actions.txt` | Залишити. Генератор переводить підрахунок позик ШІ у відповідний scope. |
| `RandomEvents.txt` | Залишити. Подія 728 узгоджує допуск цілі з її відбором. Видалення тесту не усуває шлях до порожньої `claims_province`. |
| `00_on_actions.txt` | Залишити. Генератор захищає виклики економічних ідей і перевірки `owner` та `FROM`. |
| `decisions/Russia.txt` | Залишити. Поточний сценарій перенесення столиці вимагає 1703 року та Global Trade. Видалення поверне доступність раннього перенесення. |
| `00_colonial_regions.txt` | Залишити разом із генератором та локалізацією. Повернення ванілі забере назви колоніальних регіонів RIP. |
| `rise_of_the_ottomans.txt` | Залишити. Перекриття прибирає ванільний `default = yes`, щоб мод мав єдину активну закладку за замовчуванням. |
| `history/advisors/PolandRussia.txt` | Переоцінено з 55%. Зіставлення за `advisor_id` показало 98 ванільних і 152 модових записи. Додано 54 радників, дев’ять спільних записів мають різні ігрові поля. Повне видалення забере власних радників і зміни для Острозьких, Федорова та інших. |
| `00_trading_policies.txt` і `00_religious_conversions.txt` | Залишити. `build_church_support.py` бере встановлену ваніль і додає церковні умови. Обмеження застосовано в трьох воротах доступу до торгової політики. Ручне переформатування згенерованого файла відтворення не переживе. |
| `RussianNation.txt`, `Russian_alliances.txt`, `Baltic_alliances.txt` | Залишити. Пакет керує формуванням, претензіями, історичними підданствами та місцем Січі в дипломатичній історії. |
| `WoC_Austrian_Missions`, `WoC_Tatar_Missions`, `Estates`, `01_monuments`, `zz_group_ideas` | Залишити чинні перекриття. Перші два тримають інтеграцію місій із рядами DLC. Решта обслуговує стани, спільні монументи та ідеї. |
| `RIP_RUS_government_reforms`, `00_country_ideas`, `01_scripted_effects_for_on_actions` | Залишити як частини поточних реформ, розподілу ідей та обробників. |

За цією ревізією тематичний відсоток не виправдовує видалення цілого файла. Для подальшого зменшення розміру потрібні окремі патчі генераторів із перевіркою еквівалентності скриптів або перевірені зміни ігрової поведінки.

[Посібник із перевірки локалізації](LOCAL_RIP_LOCALISATION_REVIEW.uk.md)

# Перевірка тексту мода на «машинний» стиль

Звіт створено `tools/ai_text_audit.py`. Він шукає евристичні ознаки тексту, написаного мовною моделлю, і нічого не змінює у файлах мода. Оцінка — зважені збіги на 1000 слів плюс штрафи за тире, знаки оклику, трійні переліки, рівну довжину речень і повтор початків речень. Вона показує, куди дивитися, а не доводить авторство.

Перевірено файлів: 229, слів: 336864, збігів: 82.

| Висновок | Файлів |
|---|---:|
| перепишіть | 2 |
| перегляньте | 7 |
| дрібні правки | 125 |
| чисто | 95 |

## Найчастіші штампи

| Штамп | Разів | Порада |
|---|---:|---|
| `fostering` | 11 | канцелярська дія; конкретне дієслово |
| `foster` | 6 | канцелярська дія; конкретне дієслово |
| `leverage` | 6 | канцелярська дія; конкретне дієслово |
| `serves as a` | 5 | «є/слугує»; пряме дієслово |
| `serve as a` | 5 | «є/слугує»; пряме дієслово |
| `navigate` | 4 | канцелярська дія; конкретне дієслово |
| `stands as the` | 4 | «є/слугує»; пряме дієслово |
| `stands as a` | 4 | «є/слугує»; пряме дієслово |
| `симфонія` | 3 | образний штамп |
| `палітра` | 3 | образний штамп |
| `serves as the` | 2 | «є/слугує»; пряме дієслово |
| `unwavering` | 2 | словник моделі; простіше слово |
| `woven into` | 2 | поетичне тло; перевірте, чи воно потрібне |
| `beacon of` | 2 | образний штамп; назвіть установу чи факт |
| `stand as the` | 2 | «є/слугує»; пряме дієслово |
| `різноманітністю` | 1 | слово-наповнювач |
| `різноманітність` | 1 | слово-наповнювач |
| `not merely a defensive principality but` | 1 | конструкція «не лише…, а й…»; скажіть одне |
| `testament to` | 1 | образний штамп; назвіть установу чи факт |
| `not just a tool, but` | 1 | конструкція «не лише…, а й…»; скажіть одне |
| `serve as the` | 1 | «є/слугує»; пряме дієслово |
| `fostered` | 1 | канцелярська дія; конкретне дієслово |
| `whisper of` | 1 | поетичне тло; перевірте, чи воно потрібне |
| `not only govern the hetmanate, but also` | 1 | конструкція «не лише…, а й…»; скажіть одне |
| `не лише попередні реформи й прапорці, а й` | 1 | «не лише…, а й…»; один твердий факт |

## Файли з найвищою оцінкою (перші 40)

| Файл | Слів | Оцінка | Тире | Окл. | Сер. довжина речення | Висновок |
|---|---:|---:|---:|---:|---:|---|
| `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 1767 | 20.6 | 0 | 0 | 11.0 | перепишіть |
| `localisation/RIP_QAS_realm_l_english.yml` | 316 | 17.7 | 0 | 0 | 10.9 | перепишіть |
| `localisation/replace/RIP_NOV_content_l_english.yml` | 363 | 12.9 | 0 | 0 | 11.3 | перегляньте |
| `docs/RUSSIAN_ORTHODOX_README.md` | 873 | 10.7 | 3 | 2 | 5.8 | перегляньте |
| `docs/EVENT_CHAIN_FIXES_20261027.uk.md` | 144 | 10.4 | 0 | 0 | 6.5 | перегляньте |
| `docs/GFX_INTERFACE_VISION.uk.md` | 1339 | 10.1 | 10 | 0 | 7.0 | перегляньте |
| `docs/COMMENTS_AND_DOCS_RATING_20261206.uk.md` | 60 | 10.0 | 4 | 0 | 10.0 | перегляньте |
| `docs/REGIONAL_CAMPAIGNS_IMPLEMENTATION.uk.md` | 294 | 9.2 | 0 | 0 | 11.3 | перегляньте |
| `docs/RUTHENIAN_PETITIONS.uk.md` | 67 | 9.0 | 0 | 0 | 11.2 | перегляньте |
| `docs/WEST_RUTHENIAN_CULTURAL_MANEUVER.uk.md` | 904 | 8.0 | 19 | 0 | 15.1 | дрібні правки |
| `localisation/replace/RIP_CHR_content_l_english.yml` | 458 | 7.9 | 0 | 0 | 9.3 | дрібні правки |
| `docs/ALTERNATIVE_HISTORY_LABELS_20261021.uk.md` | 501 | 7.8 | 6 | 0 | 6.4 | дрібні правки |
| `docs/RELIGION_SETTLEMENT_VERIFICATION.uk.md` | 429 | 7.7 | 8 | 0 | 7.6 | дрібні правки |
| `docs/CHURCH_BALANCE_PROTOCOL.uk.md` | 586 | 7.7 | 5 | 0 | 6.3 | дрібні правки |
| `docs/GAME_DESIGN_DOCUMENT.uk.md` | 2203 | 7.6 | 19 | 0 | 6.8 | дрібні правки |
| `docs/INTERFACE_REVIEW.uk.md` | 317 | 7.6 | 4 | 0 | 6.9 | дрібні правки |
| `docs/CHURCH_LOAD_CRASH_20260912.uk.md` | 318 | 7.5 | 3 | 0 | 6.6 | дрібні правки |
| `docs/KYIV_DNIEPER_HISTORICAL_PROCESSES.md` | 1075 | 7.5 | 6 | 4 | 6.5 | дрібні правки |
| `localisation/replace/RIP_MOS_RUS_content_l_english.yml` | 283 | 7.4 | 0 | 0 | 11.8 | дрібні правки |
| `docs/core_ruthenia_visual_prompts.md` | 2191 | 7.4 | 6 | 0 | 20.7 | дрібні правки |
| `localisation/RIP_shared_belarus_affairs_l_english.yml` | 3245 | 7.2 | 1 | 0 | 8.8 | дрібні правки |
| `docs/ARCHITECTURE_UX_ART_REVIEW_20261129.uk.md` | 1361 | 7.1 | 17 | 0 | 9.3 | дрібні правки |
| `docs/CHERNIHIV_HISTORICAL_PROCESSES.md` | 941 | 7.0 | 21 | 0 | 6.9 | дрібні правки |
| `docs/GOVERNMENT_STATUS_REDESIGN.uk.md` | 517 | 7.0 | 5 | 0 | 6.9 | дрібні правки |
| `localisation/RIP_shared_ruthenian_diaspora_layout_l_english.yml` | 2444 | 6.9 | 0 | 0 | 18.0 | дрібні правки |
| `docs/NOVGOROD_ZALESYE_MANSUR_JAGOLDAI_SYSTEM.md` | 395 | 6.8 | 1 | 0 | 17.2 | дрібні правки |
| `docs/GOL_STEPPE_BASELINE_20261216.uk.md` | 308 | 6.8 | 0 | 0 | 9.9 | дрібні правки |
| `docs/SOVEREIGN_ACCORDS_AND_CAMPAIGN_BALANCE.uk.md` | 619 | 6.8 | 6 | 0 | 6.3 | дрібні правки |
| `docs/RELIGION_MECHANICS_ATLAS.uk.md` | 1558 | 6.5 | 22 | 0 | 7.1 | дрібні правки |
| `docs/CHURCH_REDESIGN_VERIFICATION.uk.md` | 1375 | 6.5 | 12 | 0 | 6.5 | дрібні правки |
| `localisation/RIP_PRL_realm_l_english.yml` | 2123 | 6.5 | 3 | 0 | 10.2 | дрібні правки |
| `docs/PLT_POLOTSK_MISSIONS_20261124.uk.md` | 878 | 6.5 | 4 | 0 | 6.9 | дрібні правки |
| `localisation/RIP_shared_government_powers_l_english.yml` | 1090 | 6.3 | 0 | 0 | 10.7 | дрібні правки |
| `docs/PRIVILEGE_ART_HANDOFF_20261112.uk.md` | 95 | 6.3 | 0 | 0 | 6.3 | дрібні правки |
| `docs/GC_ICON_AI.uk.md` | 238 | 6.3 | 3 | 0 | 6.4 | дрібні правки |
| `docs/WORKSHOP_LISTING.md` | 527 | 6.3 | 10 | 0 | 7.1 | дрібні правки |
| `docs/GREEK_CATHOLIC_CURIA_BALANCE.uk.md` | 623 | 6.3 | 6 | 0 | 6.7 | дрібні правки |
| `localisation/RIP_UZH_realm_l_english.yml` | 9202 | 6.2 | 15 | 0 | 11.7 | дрібні правки |
| `docs/UC_EDUCATION_AND_REMEMBRANCE.uk.md` | 243 | 6.2 | 0 | 0 | 6.4 | дрібні правки |
| `docs/GAME_DESIGN_REVIEW_20261125.uk.md` | 1216 | 6.2 | 7 | 0 | 12.4 | дрібні правки |

## Приклади рядків для правки

### `localisation/RIP_QAS_realm_l_english.yml`

- `loyal_tatar_vassal_desc` (збіг `unwavering`): This Tatar khanate has proven its unwavering loyalty to our cause.
  Порада: словник моделі; простіше слово.
- `qasim_khanate_capital_desc` (збіг `serves as the`): This city serves as the capital of the Qasim Khanate, a Tatar vassal state providing cavalry strength and legitimacy.
  Порада: «є/слугує»; пряме дієслово.

### `localisation/replace/RIP_NOV_content_l_english.yml`

- `desc_nov_birch_bark_tradition_mod` (збіг `foster`): Widespread literacy among townsfolk and records inscribed on birch bark foster practical ingenuity and lively communal councils.
  Порада: канцелярська дія; конкретне дієслово.

### `docs/RUSSIAN_ORTHODOX_README.md`

- рядок 141 (збіг `Симфонія`): russian_orthodox.9 - Симфонія церкви і держави
  Порада: образний штамп.
- рядок 249 (збіг `різноманітністю`): 4. Релігійна Єдність: Інквізиція корисна для великих імперій з релігійною різноманітністю
  Порада: слово-наповнювач.

### `docs/GFX_INTERFACE_VISION.uk.md`

- рядок 139 (збіг `палітра`): і палітра → формат → обмеження.
  Порада: образний штамп.

### `localisation/RIP_shared_belarus_affairs_l_english.yml`

- `children_of_the_marshes_desc` (збіг `navigate`): The vast Pripyat wetlands have shaped our people for centuries. Local knowledge of the marshes provides us with unmatched defensive advantages against invaders who cannot navigate these t…
  Порада: канцелярська дія; конкретне дієслово.
- `river_flotilla_tactics_desc` (збіг `navigate`): Our shallow-draft boats can navigate waters impassable to foreign vessels. This mobility allows us to raid, smuggle, and transport troops through terrain that cavalry cannot cross.
  Порада: канцелярська дія; конкретне дієслово.
- `mstislavl_fortress_desc` (збіг `woven into`): Our border fortress has been besieged and rebuilt countless times. Defensive expertise is woven into our own customs.
  Порада: поетичне тло; перевірте, чи воно потрібне.
- `polesian_belarus.10.d` (збіг `fostering`): The Magdeburg rights have brought prosperity to our major cities through self-governance and merchant guilds. We could extend these privileges to more towns, fostering urban development a…
  Порада: канцелярська дія; конкретне дієслово.

### `docs/RELIGION_MECHANICS_ATLAS.uk.md`

- рядок 534 (збіг `різноманітність`): посилювати систему, першими кандидатами для окремої оцінки є різноманітність
  Порада: слово-наповнювач.

### `localisation/RIP_PRL_realm_l_english.yml`

- `prl_military_campaigns_desc` (збіг `not merely a defensive principality but`): A professional army must prove itself in battle. Through systematic conquest and expansion, we demonstrate that Pereiaslav is not merely a defensive principality but an offensive power.
  Порада: конструкція «не лише…, а й…»; скажіть одне.
- `desc_prl_fortress_city` (збіг `testament to`): Pereiaslav's fortifications are maintained to the highest standard, a testament to centuries of defensive tradition.
  Порада: образний штамп; назвіть установу чи факт.
- `prl_trubizh_crossings_desc` (збіг `leverage`): Control of the vital river fords at Pereiaslav gives us leverage over all trade flowing between Kyiv and the Left Bank. Merchants pay customs, armies pay tolls, and our coffers grow fat o…
  Порада: канцелярська дія; конкретне дієслово.

### `localisation/RIP_UZH_realm_l_english.yml`

- `UZH_bartka_desc` (збіг `not just a tool, but`): Among the Lemkos, the Bartka is not just a tool, but a symbol of pride and strength. A narrow-nosed axe with a blunt hammer on the reverse and a long handle, it serves both as a weapon an…
  Порада: конструкція «не лише…, а й…»; скажіть одне.
- `uz_establish_cultural_hub_desc` (збіг `stands as the`): Endow schools, presses, and guild halls in our capital so it stands as the chief seat of Rusyn learning.
  Порада: «є/слугує»; пряме дієслово.
- `UZH_establish_rusin_metropolis_desc` (збіг `serve as the`): We shall establish a grand metropolis that will serve as the cultural and political center for all .
  Порада: «є/слугує»; пряме дієслово.
- `UZH_mount_faith_desc` (збіг `fostered`): The unique geographic isolation of the Carpathian mountains has fostered religious tolerance among our people.
  Порада: канцелярська дія; конкретне дієслово.

### `localisation/RIP_VLN_realm_l_english.yml`

- `rip_vln_regional.3.d` (збіг `beacon of`): In Ostroh, within the province of Rivne, scholars and printers around the trilingual collegium and press appeal to the reigning court for enduring patronage. Even without an independent V…
  Порада: образний штамп; назвіть установу чи факт.

### `localisation/RIP_shared_ruthenian_neighbor_events_l_english.yml`

- `rip_tur_ruthenian.9.d` (збіг `leverage`): Greek bishops of the Phanar petition the Porte to allow Kyivan monks and scholars safe transit with printed liturgical books and charitable alms. Controlling this traffic through stamped …
  Порада: канцелярська дія; конкретне дієслово.

### `docs/RUSSIAN_ORTHODOX_IMPLEMENTATION.md`

- рядок 203 (збіг `симфонія`): : симфонія влад (five_year_pulse)
  Порада: образний штамп.
- рядок 366 (збіг `симфонія`): russian_orthodox.9 (симфонія влад)
  Порада: образний штамп.

### `localisation/RIP_CHR_realm_l_english.yml`

- `chr_pantheon.0.d` (збіг `whisper of`): The hetman's chair stands empty. Scribes seal the pantheon registers while colonels whisper of what legacy the rada might sanctify once mourning fades.
  Порада: поетичне тло; перевірте, чи воно потрібне.
- `desc_chr_sejmik_commissions` (збіг `leverage`): Voivodeship delegates harmonise our statutes with Warsaw's ledgers, keeping petitions moving while preserving our diplomatic leverage.
  Порада: канцелярська дія; конкретне дієслово.
- `desc_chr_grain_guild_ledgers` (збіг `leverage`): Permanent notaries tally every Dnieper contract, lending our factors quiet leverage in markets from Hlukhiv to Lviv.
  Порада: канцелярська дія; конкретне дієслово.
- `chr_muscovy_alliance_tt` (збіг `fostering`): Maintain an alliance with Muscovy or Russia, fostering at least 100 opinion and 50 trust.
  Порада: канцелярська дія; конкретне дієслово.

### `docs/EU4_GOVERNMENT_MECHANICS_UI_STYLE.uk.md`

- рядок 189 (збіг `Палітра`): Палітра. Метал — завжди антична латунь/золото (, , ,
  Порада: образний штамп.
- рядок 315 (збіг `палітра`): Один фокусний предмет, сильний силует, палітра з трьох кольорів, стиль
  Порада: образний штамп.

### `localisation/RIP_HET_realm_l_english.yml`

- `HET_the_kish_the_sich_rada_and_military_court_desc` (збіг `not only govern the Hetmanate, but also`): The Kish, or Zaporozhian Host, and the Sich Rada not only govern the Hetmanate, but also serve as its premier military force. The Sich Rada is composed entirely of cossacks, and any cossa…
  Порада: конструкція «не лише…, а й…»; скажіть одне.
- `het_mazepa_renaissance_desc` (збіг `foster`): Hetman Ivan Mazepa's endowments raise Baroque churches, sustain the Kyiv-Mohyla Academy, and foster scholarship across the Hetmanate.
  Порада: канцелярська дія; конкретне дієслово.
- `het_bulwark_christendom_desc` (збіг `Stand as the`): Stand as the Orthodox defender in the Balkans against Turkish expansion.
  Порада: «є/слугує»; пряме дієслово.
- `desc_het_moldovan_vassalization` (збіг `serves as a`): Moldavia serves as a loyal vassal of the Hetmanate.
  Порада: «є/слугує»; пряме дієслово.

### `localisation/RIP_shared_frontier_lordships_l_english.yml`

- `border_principalities.1.d` (збіг `serve as a`): After the failure of Dmitri Shemyaka to secure the throne of Muscovy, his descendants were granted the principality of Rylsk by the Grand Duchy of Lithuania. As Rurikid princes with legit…
  Порада: «є/слугує»; пряме дієслово.
- `border_principalities.3.d` (збіг `serve as a`): Jagoldai, a pretender to the throne of the Golden Horde, has offered to settle his followers in the lands south of Kursk in exchange for our protection. His Tatar cavalry would serve as a…
  Порада: «є/слугує»; пряме дієслово.
- `desc_border_vassal_buffer` (збіг `serve as a`): Border vassals serve as a buffer against invasion.
  Порада: «є/слугує»; пряме дієслово.

### `docs/HANDOFF.md`

- рядок 392 (збіг `не лише попередні реформи й прапорці, а й`): уряду» видає не лише попередні реформи й прапорці, а й тег (; живу
  Порада: «не лише…, а й…»; один твердий факт.

### `localisation/RIP_KIE_realm_l_english.yml`

- `dnieper_trade_hub_desc` (збіг `serves as a`): This city serves as a major hub for commerce along the Dnieper River trade route.
  Порада: «є/слугує»; пряме дієслово.
- `orthodox_education_center_desc` (збіг `serve as a`): Our lands serve as a center of Orthodox scholarship and learning.
  Порада: «є/слугує»; пряме дієслово.
- `kyiv_succession_history.13.t` (збіг `Whispers of`): Whispers of Lublin
  Порада: поетичне тло; перевірте, чи воно потрібне.
- `desc_kyivan_peoples_gathered` (збіг `fostering`): The diverse peoples of the Cesarstvo are gathered in harmony under the imperial crown, fostering internal tranquility and prosperity across the provinces.
  Порада: канцелярська дія; конкретне дієслово.

### `localisation/RIP_shared_west_ruthenian_affairs_l_english.yml`

- `desc_svydrigaylo_independent_ruthenian_state` (збіг `stands as a`): We have declared independence. The Ruthenian confederation now stands as a sovereign power, free from foreign overlordship.
  Порада: «є/слугує»; пряме дієслово.
- `svydrigaylo.103.d` (збіг `serve as a`): Kyiv has received a formal invitation from the newly independent Kyivan Confederation. The starshyna offer to elevate Kyiv to the status of joint capital, where the Orthodox metropolitan …
  Порада: «є/слугує»; пряме дієслово.
- `svydrigaylo.203.d` (збіг `serves as a`): Kyiv has accepted the invitation to join the Kyivan Confederation as joint capital. The city's metropolitan now serves as a spiritual authority for all confederation members, uniting Orth…
  Порада: «є/слугує»; пряме дієслово.

### `localisation/RIP_ZAZ_HET_missions_l_english.yml`

- `desc_orthodox_defender_war` (збіг `not just land but`): Our warriors fight with holy zeal, knowing they defend not just land but the Orthodox faith itself against foreign oppressors.
  Порада: конструкція «не лише…, а й…»; скажіть одне.
- `desc_military_sloboda` (збіг `serves as a`): This fortified sloboda serves as a frontier bastion, its garrison of soldier-settlers ready to repel raiders and hold the line against invasion.
  Порада: «є/слугує»; пряме дієслово.

### `localisation/RIP_shared_greek_catholic_union_l_english.yml`

- `rip_hgc.1.d` (збіг `shadow of`): On 19 September 1771 Pope Clement XIV, with the empress behind the petition, issued the bull Eximia regalium and made the Eparchy of Mukachevo a see in its own right. Until now its bishop…
  Порада: поетичне тло; перевірте, чи воно потрібне.
- `rip_hgc.1.d` (збіг `in the shadow of`): On 19 September 1771 Pope Clement XIV, with the empress behind the petition, issued the bull Eximia regalium and made the Eparchy of Mukachevo a see in its own right. Until now its bishop…
  Порада: штамп вступу.
- `patronize_greek_catholic_culture_decision_desc` (збіг `fostering`): We can become patrons of Greek Catholic arts, literature, and scholarship, fostering cultural flowering.
  Порада: канцелярська дія; конкретне дієслово.

### `localisation/RIP_shared_ruthenian_imperial_reckoning_l_english.yml`

- `rip_cri_yasyr_depopulation_crisis_desc` (збіг `relentless`): Years of relentless captive-raiding have depopulated neighbouring river valleys, collapsing trade tolls while packed Crimean pens breed plague and retaliatory raids.
  Порада: словник моделі; простіше слово.

### `localisation/RIP_HLC_realm_l_english.yml`

- `desc_rip_galicia_halych_see` (збіг `stands as the`): A metropolitan of Halych's own tends the province's faith and stands as the visible head of the realm.
  Порада: «є/слугує»; пряме дієслово.

### `localisation/RIP_shared_church_affairs_l_english.yml`

- `desc_rip_ro_myth_kyiv` (збіг `stands as a`): Kyiv, the cradle of baptism and mother of Rus' cities, stands as a Second Jerusalem with its ancient caves and holy shrines, strengthening the true faith.
  Порада: «є/слугує»; пряме дієслово.

### `localisation/RIP_VOL_realm_l_english.yml`

- `desc_rip_vol_synod_pluralist_settlement` (збіг `fostering`): The synod guarantees confessional coexistence across parishes, fostering open scholarship while renouncing forced conversion.
  Порада: канцелярська дія; конкретне дієслово.

## Як користуватися

Перевірку запускають командою `python -B tools/ai_text_audit.py` з кореня мода. Прапорець `--file` перевіряє окремий файл, `--stdout` друкує звіт у консоль, `--no-docs` пропускає документацію. Текст локалізації правте за STYLE_GLOSSARY: після правки запустіть `tools/localisation_replace_layout.py --update-manifest` і гейт.
