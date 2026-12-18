# Alternative Ruthenian Immersion Pack — альтернативний пакет занурення в Русь

## Проєктний документ

| Поле | Значення |
| --- | --- |
| Проєкт | Alternative Ruthenian Immersion Pack (RIP) |
| Гра | Europa Universalis IV |
| Цільова версія | 1.37.5.0 |
| Жанр | Регіональний historical/alternate-history immersion expansion |
| Географічний фокус | Русь, українське пограниччя, Полісся, Карпати, басейни Дніпра й Дністра |
| Стан документа | Production GDD, створений за фактичним inventory репозиторію |
| Canonical root | Корінь репозиторію `RIP/` |

Цей документ описує цільовий ігровий досвід і водночас фіксує різницю між
**реалізованим**, **інтегрованим, але таким, що потребує QA**, та
**запланованим**. Актуальні числа тегів, подій і перевірок наведено в згенерованому інвентарі;
інші числові оцінки нижче — історичний зріз, а не поточний підрахунок чи
обсяг контенту, гарантовано доступний в одному проходженні.

---

## 1. Core vision, історична достовірність та занурення

## 1.1. Загальний задум

RIP — це регіональний immersion expansion, який перетворює Русь із периферії
між Польщею-Литвою, Московією, Кримом, Османською імперією та Габсбургами на
самостійний політичний театр. Гравець не просто фарбує карту: він визначає,
**якою інституційною, конфесійною та культурною моделлю стане Русь у ранньому
Новому часі**.

Основна player fantasy: почати регіональною державою або прикордонною
спільнотою, пережити тиск великих держав і збудувати власний порядок —
князівську федерацію, централізоване царство, козацьку республіку,
старшинську олігархію, конституційну монархію чи багатоконфесійний торговий
простір.

## 1.2. Дизайн-пілари

### Плюральна Русь

Київ, Чернігів, Волинь, Галичина, Поділля, Закарпаття, Полісся, Переяслав і
Запорожжя мають власні державотворчі логіки. Об'єднання не повинно мати одного
«канонічного» московського або польсько-литовського фіналу.

### Пограниччя як система

Степ, Дніпро, Дністер, Карпати та сіверське порубіжжя мають впливати на
демографію, торгівлю, дипломатію й війну. Набіги, ясир, чайки, слободи,
фортеці, міграції, засічні лінії та буферні князівства мають бути пов'язаними
механіками, а не ізольованими подіями.

### Інституції замість пласких бонусів

Ідентичність держави розкривається через місії, реформи, стани, релігії,
disasters, типи підданих і дипломатичні контракти. Сильна нагорода має бути
наслідком рішення та opportunity cost, а не постійним стеком модифікаторів.

### Правдоподібна альтернативна історія

Історичний результат має бути можливим, але не примусовим. Кожний
альтернативний шлях повинен мати реальну вихідну передумову: місцеву
інституцію, претензію, династичний зв'язок, конфесійний конфлікт, торговий
інтерес або геополітичну кризу.

## 1.3. Тон і принципи занурення

- Політичні тексти подають інтереси станів і сусідів, а не сучасну
  національну телеологію.
- Назви, титули та топоніми дотримуються єдиного language style guide:
  `Kyiv`, `Chernihiv`, `Zaporizhia`, `Odesa` в англійській локалізації, з
  окремим правилом для vanilla filename compatibility.
- Спекулятивні гілки на кшталт Kyivan Shogunate або Cesarstvo позначаються в
  tooltip як **Speculative Alternate History**.
- Великі події подають не лише «правильний» вибір, а щонайменше два
  легітимні інституційні інтереси.
- Унікальні механіки повинні бути читабельними без зовнішнього wiki:
  передумова, ціна, тривалість і наслідок показуються у UI.

## 1.4. Framework історичної достовірності

Для кожного великого ланцюга встановлюється один рівень:

1. **Historical** — документовані особа, дата, інституція або війна.
2. **Plausible** — альтернативний результат, що прямо виростає з реальних
   сил та інституцій епохи.
3. **Speculative** — навмисна фантазія для replayability; ніколи не
   маскується під доведений факт.

Definition of done для історичного пакета:

- 2–4 джерела або примітка про джерельну невизначеність;
- допустиме date window;
- географічна перевірка province IDs;
- пояснення абстракцій EU4;
- відсутність анахронічних правителів і династій.

Наявні тематичні джерела проєкту: [прикордонні князівства](BORDER_PRINCIPALITIES_SYSTEM.md),
[степові набіги](STEPPE_RAIDING_SYSTEM.md), [Західну Україну](WEST_UKRAINE_HISTORY.md),
[Російську православну систему](RUSSIAN_ORTHODOX_IMPLEMENTATION.md) і
[пропозиції карти](MAP_REWORK_SUGGESTIONS.md). Їх слід доповнити бібліографією
та відділити джерела від дизайнерських інтерпретацій.

## 1.5. Гравець, кампанія й темп

- **Цільовий гравець:** досвідчений гравець EU4, якому потрібна щільна
  регіональна наративна кампанія.
- **Початок:** локальне виживання, легітимація та відбудова інституцій.
- **Середина:** вибір політичного й конфесійного шляху, боротьба за регіональну
  гегемонію.
- **Пізня гра:** федерація/імперія, модернізація, конституційний або
  автократичний settlement, інтеграція прикордоння.
- **Балансна ціль:** сила держави виникає через послідовний розвиток; один
  ранній reward не повинен одразу давати claims на пів континенту або кілька
  повноцінних idea bonuses.

---

## 2. Новий контент

Для гравця однієї з русинських держав на першому запуску показується вступ
про уряд, церковні ресурси й пізні місії діаспори. Прапорець країни запобігає
повтору після завантаження; у старому збереженні без прапорця вступ також
з'явиться один раз. Фактичний показ у грі ще не перевірений.

## 2.1. Зареєстровані держави

Актуальний інвентар можна оновити командою
`python -B tools/update_document_inventory.py`; `--check` перевіряє його
без запису. Теги — це реєстрації мода, не обов'язково нові щодо ванілі;
події — визначення у файлах мода, включно з перекриттями ванілі.

<!-- RIP_INVENTORY_START -->
- Реєстрації тегів мода: **22** (`BLR`, `HET`, `HLC`, `IZM`, `KHK`, `KRU`, `KUY`, `MSK`, `MSL`, `ODS`, `OKH`, `PDL`, `PRL`, `RPS`, `RUT`, `SMY`, `SRK`, `TRV`, `UZH`, `VLN`, `VTB`, `ZLK`).
- Події: **1167** визначень у **143** файлах `events/*.txt`.
- Гейт: **192** перевірок; кількість не означає, що вони пройшли.
<!-- RIP_INVENTORY_END -->

Приклади зареєстрованих держав:

| Тег | Робоча назва | Фокус кампанії |
|---|---|---|
| VLN | Volyn | волинська регіональна держава |
| HLC | Halych | галицько-карпатська політика |
| UZH | Huszt March / Uzhhorod | русинська ідентичність і угорське пограниччя |
| HET | Hetmanate | козацька держава та еволюція гетьманської влади |
| KUY | Kuyaba | альтернативна київська державність |
| PRL | Pereiaslav | полкова адміністрація й Дніпро |
| PDL | Podillia | прикордонна фортеця, республіка або magnate dominion |
| KRU | Київська Русь | Відновлена Русь носить цю назву від заснування. Вічева республіка має назву «Республіка Русі», церковна держава — «Київська митрополія», а Рада трьох станів або конфедеративне запрошення Свидригайла дає назву «Київська конфедерація». |
| ODS | Odesa | чорноморська торгова держава |
| SMY | Sumy Regiment | слобідський полковий устрій |
| OKH | Okhtyrka Regiment | слобідське прикордоння |
| IZM | Izium Regiment | військова колонізація степу |
| KHK | Kharkov Host | харківське козацьке прикордоння |
| RPS | Polishchuks / Polesia | Полісся та Прип'ятські болота |
| MSK | Minsk | мінський торгово-князівський центр |
| TRV | Turov | давня Турівська земля |
| VTB | Vitebsk | двинська торгівля й північна Русь |
| MSL | Mstislavl | східне білоруське прикордоння |
| BLR | Belarus | об'єднання білоруських земель |

Vanilla-теги `KIE`, `CHR`, `VOL`, `ZAZ`, `UKR`, `PLT`, `MOS/RUS` та російські
князівства отримують розширення або overrides. Для Харківського полку
використовується вільний тег `KHK`; vanilla `KHA` залишається за Mongol
ханством.

## 2.2. Місійні дерева

Історичний зріз налічував 11 mission files, 133 series і 524 визначення
місій; таблиця нижче теж описує цей зріз. Гілки часто взаємовиключні, тому
сума не дорівнює кількості місій одного проходження.

| Файл / напрям | Місій | Дизайнерська роль |
| --- | ---: | --- |
| Chernihiv | 62 | Сіверщина, Ока, grain economy, Крим, Київ, відновлення Русі |
| DOM Russia | 74 | повний тематичний override російського дерева |
| Kyiv | 49 | київська реставрація та KIE/UKR/KRU маршрути |
| Pereiaslav | 20 | полкова адміністрація, Дніпро, зерно, дипломатична спадщина |
| Поділля | 25 | Карпатський бастіон, Порубіжна республіка, Панування магнатів |
| Poland/Commonwealth | 10 | польсько-руський і козацький шар PLC |
| Russian Minors | 10 | тематичний override vanilla minors |
| Volhynia/Halych/Volyn | 66 | карпатський, балтійський, австрійський і польський paths |
| Zakarpatta | 50 | Ruthenian, Rusyn та Uhro-Rusyn identities |
| Zaporozhie | 142 | Ottoman, Russian, Horde, Ukrainian та Polish branches |
| Hetmanate | 16 | Khmelnytsky, Mazepa й Rozumovsky arcs |

Чинні регіональні доповнення до цього зрізу:

| Теги | Дерево та його стан у коді |
| --- | --- |
| `VTB`, `MSK`, `MSL` | `Belarus_Missions.txt` дає кожному князівству 3 власні та 7 спільних місій. Спільний шлях веде від самостійності й міських прав до об'єднання. |
| `BLR` | У тому ж файлі 12 місій сформованої Білорусі про оборону Смоленська, торгівлю Дніпром, статут і конфесійний мир. |
| `PLT` | Окреме полоцьке дерево у `PLT_Polotsk_Missions.txt` має 13 місій. |
| `RPS`, `TRV` | У `Polesia_Missions.txt` реалізовано по 3 власні та 8 спільних місій. Останні нагороди враховують вибір щодо промислів або права подавання кафедри. |
| `SMY`, `OKH`, `IZM`, `KHK` | `Sloboda_Missions.txt` дає кожному полку 2 власні та 11 спільних місій. Дерево охоплює залоги, полковий устрій, поселення, союзи й вихід до Азовського моря. Кожен полк має власний набір ідей. |

Кількість і зв'язки визначено за файлами місій. Відображення в інтерфейсі
та темп проходження потребують ігрової перевірки.
[Кампанії Полісся та Турова](REGIONAL_CAMPAIGNS_IMPLEMENTATION.uk.md)

Окрема закладка 1444 року додає рекомендовані старти поряд із ванільними
закладками.

## 2.3. Події та рішення

Історичний зріз інших категорій (не поточний inventory):

- 27 active decision files і 131 decisions;
- 26 історій країн, 67 історій провінцій, 4 історії дипломатії,
  8 historical wars та 1 advisor history.

Основні event families:

- Чернігів, підприємництво, pantheon і Ruina;
- Cossack Revolts, Steppe Raiding, chaiky й Zaporizhian Crisis;
- Гетьманщина, succession, Legacy Eras, Moldova та Khmelnytsky;
- Greek Catholic, Russian Orthodox, Raskol, Union of Brest і Crusades;
- Ужгород, Волинь, Галичина, Поділля, Полісся й Білорусь;
- Border Principalities, Qasim Khanate, Dniester й Moldavian frontier;
- Kyiv–Dnieper та South/West Ukraine historical packages;
- Women in History — навмисний exact-filename override vanilla, який потребує
  окремого regression review.

Основні decision packages: формування Ruthenia, Hetmanate, Kuyaba,
Volyn–Halych, Polesia та Belarus; київські імперські моделі; Great Rada,
реєстр, чайки, слободи; подільські шляхи; греко-католицтво й російське православ'я;
Orthodox Crusade; Dniester, Moldova, South Ukraine та eastward expansion.

## 2.4. Системний контент і assets

| Категорія | Історичний обсяг |
| --- | ---: |
| Урядові реформи | 107 |
| Групи національних ідей | 18 |
| Disasters | 12 |
| Religions | 2 |
| Описи церковних аспектів і благословень | 21 |
| Стани | 5 визначень у моді. Чотири перекриття ванілі та окремий стан магнатів. |
| Custom estate privileges | 17, з них 4 Jewish/Burgher |
| Великі споруди | 2 |
| Типи васалітету | 1 (`princedom`) |
| Приводи до війни й воєнні цілі | 2 / 2 |
| Описи подієвих модифікаторів | 1054 (1028 неповторних ID) |
| Локалізація | 42 файли, 8728 рядків-ключів; 8486 зі звичним відступом |
| Зображення | 23 TGA, 18 DDS, 6 файлів інтерфейсу, обкладинка |

Повний перелік тегів, рівнів і переходів наведено в
[карті урядових реформ](GOVERNMENT_REFORMS_MAP.uk.md).

Наявність прапорів для зареєстрованих тегів перевіряється окремо. У release
assets не враховуються `.tga.bak`; це резервні копії, а не ігровий контент.

---

## 3. Системи, механіки та зміни

## 3.1. State formation та identity state machine

Country flags, scripted triggers, decisions і mission-refresh events формують
взаємовиключні державні шляхи: Kyivan Rus, федеративна Русь, Cesarstvo,
Sich/Hetmanate, три закарпатські ідентичності, волинські Austrian/Polish paths
і подільські political models. Кожний path повинен мати:

- один canonical activation flag;
- один exit/refresh effect;
- взаємовиключність у potential;
- визначений спосіб переходу тега;
- save/load test і AI fallback.

## 3.2. Степ, набіги та прикордонна колонізація

Цільовий loop: **загроза набігу → оборонна інвестиція → військова відповідь →
демографічний/торговий наслідок**. До нього входять ясир, devastation,
chaiky, register, Great Rada, Sloboda settlement, засічні лінії, калмицькі й
ногайські міграції. Грошова нагорода raids має масштабуватися від доходу та
ризику, а не бути фіксованим раннім джерелом сотень дукатів.

## 3.3. Релігійні моделі

Greek Catholic моделює східний обряд у сопричасті з Римом, Russian Orthodox —
інституціоналізацію патріархату, Third Rome, Symphonia та внутрішній розкол.
Orthodox Crusade розширює конфесійну дипломатію.

У коді існують і `aspects`, і `blessings`, але їхня activation contract ще не
завершена: релігії повинні обрати сумісну з EU4 модель і явно підключити список
механік. Не слід одночасно змішувати Protestant-style aspects і Coptic-style
blessings без підтвердженої підтримки engine.

## 3.4. Уряд, стани та внутрішня політика

Реформи охоплюють князівські assemblies, appanages, Cossack Host, Kosh
вибори коша, січове братство, довічне гетьманство, олігархію старшини, урядування
control, Podillian, Galician, Volhynian, Pereiaslav і Uzhhorod models.

RIP доповнює чотири ванільні стани: духівництво, шляхту, міщан і козацтво.
П'яте визначення належить магнатам (`estate_magnates`). Доступ до стану
залежить від тегу й устрою. Він має власні привілеї, завдання сейму та
окрему іконку в кадрі 16 обох смуг станів. Чотири привілеї міщан
відображають єврейські економічні інституції: відкуп податків, кредит,
автономію кагалу й чорноморські торгові мережі.

## 3.5. Diplomacy, subjects і прикордонні князівства

`princedom` — автономний неанексований тип підданого для федеративної моделі.
Border Principalities моделюють зміну лояльності Рильська, Глинських,
Яголдая й Сіверщини між Литвою та Московією. Додаткові контури: Qasim Khanate,
Lipka Tatars, Moldavian protectorates і Orthodox coalitions.

## 3.6. Економіка й регіональний розвиток

Ключові economic identities: Dnieper grain exchange, чорнозем, Sloboda,
Dniester estuary, Lviv fairs, Magdeburg Law, Black Sea trade та Jewish credit
networks. Palanok Fortress і Zaporozhian Sich є physical progression anchors.
Monument tiers мають давати 3–6 сфокусованих ефектів, а не окреме друге
національне idea set.

## 3.7. Claims, CB та pacing

Регіональні minor paths мають орієнтир 50–120 постійний-claim provinces за
повний маршрут. Великі `region` rewards дозволені після контролю 40–60%
регіону; ранні або віддалені claims краще робити 25-річними чи замінювати CB.
Особливої ревізії потребують Kyiv/KRU expansion, повні Russia rewards та
далекі Baltic/Scandinavian rewards. PU/vassalization/tributary CB мають бути
обмежені duration, географією та взаємовиключними виборами.

## 3.8. Балансна матриця

Для першого стабільного релізу:

- discipline з одного джерела: здебільшого 2.5–5%;
- administrative efficiency: не більше 5% за один рідкісний late reward;
- yearly patriarch authority: звіряти з vanilla scale (`0.005`, а не `0.5`);
- estate loyalty equilibrium/influence: decimal scale (`0.10`, не `10`);
- постійний global autonomy: обережно, типово не нижче `-0.05` за один source;
- mission reward: стандартно 50–200 mana, 1,200+ лише для унікального
  endgame-моменту з великим opportunity cost;
- попередній tier modifier видаляється перед додаванням наступного.

---

## 4. Технічна імплементація, структура файлів і GitHub workflow

## 4.1. Canonical root і loader contract

Єдиний активний корінь — `RIP/`. Engine-facing файли допускаються лише у
підтримуваних каталогах:

```text
RIP/
├── common/<EU4 subsystem>/
├── customizable_localization/
├── decisions/
├── events/
├── gfx/
├── history/
├── interface/
├── localisation/
├── missions/
├── descriptor.mod
└── thumbnail.png
```

`docs/`, `tests/`, `tools/` і вихідні зображення в `art_src/` лежать
поза Workshop ZIP. Склад пакета визначає
[політика складання](../tools/data/release_package_policy.json).

## 4.2. Міграція RIP-fresh2

Колишній `RIP-fresh2` був другою повною копією моду в активному корені. EU4
не шукає рекурсивно новий mod root, тому 134 audited game-layer nested-only
paths не завантажувалися, а 240 розбіжних game-layer дублікатів не можна було
безпечно копіювати нагору.

Міграцію виконано як Git integration, а не як видалення історії:

```text
archive/pre-flatten-root ───────┐
                               ├─ 1b51af9b (real two-parent merge)
archive/rip-fresh2 @ 07cf176d ─┘
                                      └─ 2691c70a (remove gitlink)
```

Результат:

- nested-only game content інтегрований у canonical root;
- non-conflicting outer fixes збережені three-way merge;
- mode-`160000` gitlink і порожній `RIP-fresh2` прибрані;
- commit вкладеної історії захищений archive-гілкою і merge ancestry;
- reset, force-push і масове перетирання дерева не застосовувалися.

Повний технічний запис: [CANONICAL_ROOT_MIGRATION.md](CANONICAL_ROOT_MIGRATION.md).

## 4.3. Нормалізовані нестандартні каталоги

- `common/blessings` консолідовано в `common/church_aspects`;
- placeholder `common/RIP.txt` відсутній;
- `common/decisions/RussianNation.txt` переміщено до `/decisions` і тепер
  навмисно shadow-ить vanilla filename;
- інертний `common/country_flags/rip_flags.txt` видалено — country flags не
  потребують декларацій;
- `common/modifiers/RIP_VOL_modifiers.txt` видалено після reference audit;
- `restored_ruthenia` розділено на namespaced province/country modifiers у
  `common/event_modifiers`, тому він не конфліктує з vanilla ID і не змішує
  областей.

## 4.4. Умова цілості країн

Кожний новий тег проходить ланцюг:

```text
country_tags mapping
  → common/countries definition
  → history/countries setup
  → gfx/flags/<TAG>.tga
  → country_colors entry
  → TAG / TAG_ADJ localisation
```

CI має відхиляти PR, якщо бракує хоча б одного обов'язкового елемента.
Filename може зберігати vanilla spelling для VFS override, тоді як UI
localisation використовує style guide.

## 4.5. Правила перекривання ванілі

Є два типи зміни:

- **additive content** — унікальний файл/ID, що завантажується поруч із vanilla;
- **override** — той самий virtual filename або semantic ID, який змінює
  vanilla поведінку.

Усі overrides вносяться до allowlist із причиною. Відомі великі кандидати:
`DOM_Russia_Missions`, `TR_Russian_Minors_Missions`,
`RuthenianNation`, base cultures/governments/estates, province та war history.
`replace_path` використовується лише коли справді треба приховати весь vanilla
каталог; bookmarks залишаються additive.

### Реєстр файлових перекриттів EU4 1.37.5.0

У [переліку шляхів](data/vanilla_override_paths.txt) зафіксовано 131 збіг відстежуваних шляхів ігрових даних з інсталяцією 1.37.5.0. Для семи пріоритетних файлів нижче наведено призначення та команду перевірки. Для порівняння кожного запишіть відповідний шлях у `$rel` і виконайте з кореня мода `git diff --no-index -- "$env:EU4_DIR/$rel" "$rel"`, де `EU4_DIR` вказує на каталог цієї версії гри. Код виходу 1 означає, що файли відрізняються.

Рішення щодо кожного з 153 вихідних файлів і підстави для вилучення або збереження наведено в [аудиті ванільних перекриттів](VANILLA_OVERRIDE_SCOPE_20261208.uk.md).

| Шлях | Причина перекриття | Перевірка |
|---|---|---|
| `common/governments/00_governments.txt` | Додати реформи RIP до рівнів ванільних форм правління | `python -B tests/check_government_reforms.py` |
| `common/cultures/00_cultures.txt` | Визначити культурні групи та імена мода зі збереженням ванільних ключів | `python -B tests/check_culture_key_compatibility.py` |
| `common/scripted_effects/01_scripted_effects_for_on_actions.txt` | Оновити провінційні модифікатори Чернігова й Гетьманату при зміні власника або товару | `python -B tests/check_government_names.py` |
| `interface/countrygovernmentview.gui` | Приєднати панель стану уряду до ванільного вікна | `python -B tests/check_government_status_ui.py` |
| `interface/countryreligionview.gui` | Вбудувати церковні панелі та кнопку Унії | `python -B tools/build_church_gui.py --check` |
| `interface/parliament.gui` | Відображати назви парламентів мода | `python -B tests/check_parliament_names.py` |
| `interface/provinceview.gui` | Додати провінційну панель обряду до ванільного вікна | `python -B tools/build_church_gui.py --check` з установленою EU4 |

## 4.6. Branching і pull requests

- `main` — лише release-ready commits;
- `integration/*` — великі міграції та multi-subsystem stabilization;
- `feat/<system>` — новий content;
- `fix/<loader-or-id>` — технічна корекція;
- `balance/<tag-or-system>` — лише числовий баланс;
- `archive/*` — read-only історичні refs, ніколи не джерело release ZIP.

Один PR вирішує одну subsystem-проблему. PR template повинен містити:

- що це змінює для гравця;
- перелік файлів і vanilla overrides;
- migration notes для IDs/flags;
- test matrix і error-log delta;
- screenshots для місій/UI;
- historical sources для нового наративного контенту.

## 4.7. CI та release pipeline

Мінімальні checks:

1. `git diff --check`, відсутність conflict markers.
2. Перевірка розбору Clausewitz і CWTools.
3. Duplicate ID і unresolved-reference scans.
4. Перевірка цілості тегів.
5. Локалізація: UTF-8 з BOM, заголовок `l_english:`, відступи, повторені ключі.
6. Дозвільний перелік зіткнень із ваніллю.
7. Заборона nested `.git`, mode `160000`, nested `descriptor.mod`, невідомих
   loader directories і `.bak` у release.
8. Smoke load, новий `error.log`, save/load і AI observer run.

Release створюється з loader allowlist, має SemVer tag, changelog і ZIP без
`.git`, `.claude`, `.cpatch`, `.venv`, `.pytest_cache`, `.vscode`, `docs`,
tests, diagnostics і backups. Steam item `2563577714` оновлюється тільки з
tagged release. Локальну й Workshop-копію моду не можна активувати одночасно.
Відтворюваний збирач пакунка й передпублікаційну перевірку маніфесту шляхів
і SHA-256 хешів реалізовано в [tools/build_release_package.py](../tools/build_release_package.py)
за політикою [tools/data/release_package_policy.json](../tools/data/release_package_policy.json)
та контрактом [tests/check_release_package.py](../tests/check_release_package.py).

---

## 5. Дорожня карта

## Віха 0 — відновлення канонічного кореня

**Стан: виконано в integration branch.**

- [x] Захистити outer і nested історії archive refs.
- [x] Виконати real two-parent three-way merge.
- [x] Інтегрувати nested-only content у canonical root.
- [x] Прибрати gitlink `RIP-fresh2` без reset/force-push.
- [x] Відновити canonical design docs із pre-flatten history.
- [x] Нормалізувати `common/decisions`, `common/modifiers`,
  `common/country_flags`, `common/blessings` і placeholder `common/RIP.txt`.
- [x] Розділити `restored_ruthenia` за scope та namespace.
- [x] Пройти smoke-load і regression review перед merge у `main`.

## Віха 1 — правильність для рушія

**Без цього випуску не буде.**

- [x] Призначити Харківському полку вільний тег `KHK` замість vanilla `KHA`.
- [x] Виправити mappings або filenames `Chernihiv`, `Kyiv`, `Zaporizhia`,
  `Kharkov_Host`; видалити застарілий orphan `Rus.txt`.
- [x] Додати flags для RPS, MSK, TRV, VTB, MSL, BLR.
- [x] Додати RPS/VTB name й adjective localisation та ODS country colour.
- [x] Консолідувати 26 duplicate event-modifier IDs, 10 opinion IDs і
  повторені скриптові тригери.
- [x] Завершити aspects/blessings wiring.
- [x] Виправити mission series/slot collisions і case typo `NOt`.
- [x] Перевірити всі province IDs та same-ID/different-filename histories.
- [x] Винести `ZAZ_branch_debug` із release.

Exit criteria: CWTools без parse errors; tag/reference checks зелені; новий
EU4 `error.log` не містить mod-caused engine errors; нова гра та save/load
проходять успішно.

## Віха 2 — локалізація та історична перевірка

- [x] Уніфікувати BOM/header/indentation за vanilla 1.37.5.
- [x] Додати стандартний відступ до 242 zero-indented English keys.
- [x] Консолідувати 702 duplicate English keys і 1,209 redundant occurrences,
  починаючи з тих, що мають різні значення.
- [x] Виправити malformed localisation і неправильні POL/VIT keys.
- [x] Завершити EN як source language; позначити FR/DE/ES як partial, доки не
  буде повного покриття.
- [x] Запровадити topographic/style glossary.
- [x] Прибрати анахронічні династії та сучасні політичні прізвища.
- [x] Додати source note й authenticity tier до ключових event chains.

## Віха 3 — альфа балансу й темпу

- [x] Виправити scale errors loyalty, autonomy, patriarch authority та інші
  значення, що відрізняються від vanilla приблизно у 10–100 разів.
- [x] Прибрати накопичення постійний tier modifiers.
- [x] Нормалізувати надсильні ideas, reforms, privileges і Sich monument.
- [x] Скоротити надмірні mana rewards і income-independent raid payouts.
- [x] Переглянути KIE/KRU, Russia та long-range claim bursts.
- [x] Обмежити PU/vassal/tributary CB duration і кількість одночасних цілей.
- [ ] Провести 10 прогонів ШІ-спостерігача до 1650 року та 3 ручні репрезентативні кампанії. [Стан замірів](BALANCE_PLAYTEST_REPORT.md).

## Віха 4 — бета зображень та інтерфейсу

- [x] Замінити placeholder icons для CHR/UZH missions.
- [x] Завершити bespoke reform, privilege й event-picture assets.
- [x] Додати відсутні прапори; видалити `.bak` із source/release.
- [x] Перевірити readability місійних ліній і tooltip completeness.
- [x] Підготувати Workshop thumbnail, screenshots і feature list.

## Віха 5 — географія й розширення пізньої гри

RIP використовує геометрію та ідентифікатори провінцій EU4 1.37.5.0.
Каталогу `map/` у випуску немає. Географію реалізовано через історію
власників, ядер, столиць і фортів у `history/provinces/`, динамічні назви
в `common/province_names/` та умови місій і рішень на чинних провінціях.

- Бєлгород і Харків представлені датованими столицями провінції 291.
- Кодак моделює форт 1635 року в провінції 1944, яка також представляє
  Чигирин у відповідний період Гетьманщини.
- Хаджибей, Очаків і Одеса представлені в історії провінції 282. У 1794
  році історія столиці переходить до назви «Одеса».
- Біла Церква й Кременчук не мають власних провінцій. Молдовський контент
  використовує чинні провінції й області. Окремі провінції потребують
  перемальовування карти. [Географічні рішення й пропозиції](MAP_REWORK_SUGGESTIONS.md)

Пізні сценарії охоплюють старообрядців, уділи, донські й черкеські
набіги, османську відповідь, ринок Кафи, гайдамаччину, братства, міські
мережі, поділи та пізні шляхи Галичини й Волині.

## Що вважати готовим до випуску

Версія готова до публікації, коли advertised systems не просто присутні у
файлах, а:

- [ ] reachable та локалізовані;
- [ ] збалансовані за результатами ігрових випробувань;
- [ ] сумісні із save/load;
- [ ] працюють для AI;
- [ ] не створюють незадокументованих vanilla overrides.
