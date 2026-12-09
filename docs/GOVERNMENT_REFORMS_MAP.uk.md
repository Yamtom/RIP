# Карта унікальних урядових реформ RIP

Актуально для EU4 **1.37.5**. Карта описує фактичну реєстрацію у
`common/governments/00_governments.txt`, а не лише місце визначення реформи.

Оновлення 21 жовтня 2026 року: [огляд 133 реформ і поточних блоків назв](GOVERNMENT_AUTHENTICITY_105.uk.md)
містить таблицю всіх визначень і межі доведеності балансу. Чотирнадцять
доданих республіканських і теократичних реформ KIE/HLC/VLN/UZH мають лише
рольове зіставлення, без кампанійної числової сертифікації. Ця карта зберігає
опис переходів між реформами.

Оновлення 19 жовтня 2026 року: на карту й у покриття внесено шість реформ — п'ять «віри
та кордонів» (`zaz_orthodox_knighthood_reform`, `hlc_stauropegion_brotherhood_reform`,
`chr_vetka_asylum_reform`, `pdl_kamianets_concordat_reform`, `plt_sophian_autonomy_reform`),
які коміт 855fdd80 додав без реєстрації в гейтах, і нову `uzh_carpathian_captaincy_reform`
(M5/R5). Дві наявні реформи M5, `prl_border_fortress_reform` і `pdl_carpathian_bastion_reform`,
тепер несуть `rip_border_watch_mechanic`. Усі шість мають лише рольове зіставлення:
кампанійну числову межу не сертифіковано. Опис нових механік —
[BORDER_MECHANICS_20261019.uk.md](BORDER_MECHANICS_20261019.uk.md).

## Легенда

- `M1–M11` — тіри монархії;
- `R0–R13` — базова реформа і тіри республіки;
- `Th1` — перший тір теократії;
- `T1` — перший тір племінного уряду;
- `A ≈ B` — взаємовиключні реформи одного тіру;
- `A → B` — розвиток системи або перехід між формами; коли перехід виконує
  скрипт, стрілка має підпис `decision`, `event` чи `mission`;
- `†` — реформа зберігає доступ після зміни тегу через self/origin gate;
- `regional` — доступ визначає руська культура, а не конкретний тег.
- `Kyivan` — потрібна київська попередня реформа; `predecessor` — потрібна
  конкретна попередня реформа тієї самої гілки; `global` — немає національного
  або культурного обмеження.

## Огляд тегів

| Тег або lineage | Унікальна система | Основні переходи |
|---|---|---|
| `KIE`, `KRU` | шість базових форм і спільна руська драбина | `KIE → KRU` через рішення; `KIE` також може утворити `UKR`; три factional-форми автоматично змінюються за впливом станів |
| `CHR` | три дороги Сіверського віча та Зернова дирекція | дві дороги переходять у монархію; Дирекція доступна і монархії, і республіці |
| `HLC` | польський та австрійський конституційні шляхи | `HLC → VOL†/UKR†` зберігає HLC-lineage |
| `VLN` | волинська станово-конфесійна драбина | `VLN → VOL†/UKR†`; міські інститути відкриті всьому руському культурному регіону |
| `PDL` | дністровсько-кам’янецький, прикордонно-козацький і магнатський шляхи | `PDL → VOL†/UKR†`; стандартне формування Ruthenia відбувається через `UKR`, не `RUS` |
| `VOL` | носій успадкованої HLC/VLN/PDL-системи та західноруських місій | продовжує origin-гілку попередника й може перейти до `UKR` без втрати культурної драбини |
| `UZH` | Паланок, комітат, Ужгородська унія та три ідентичності | частина реформ має еквіваленти у монархії й республіці |
| `LIT` | Велике князівство, рада, канцелярія, сейм і Статут | союзна корона `≈` окрема корона; відкладення питання не закриває обидва фінали |
| `PRL` | давня князівська та полкова республіканська гілки | місія відкриває перехід у республіку; `PRL → HET` нормалізує уряд |
| `ODS` | Одеська торгова республіка | історичний release 1794–1805 або вільний порт Хаджибея після Global Trade |
| `ZAZ` | чотири базові дороги та пізня січова драбина | республіканський `ZAZ → HET`; Sacred Order/Horde лишаються окремими фіналами |
| `HET` | старшинська, полкова, академічна та залежна колегіальна драбина | рішення ставлять flags для полкової й академічної реформ; Колегію накладає окрема подія |

`IZM`, `KHK`, `OKH` і `SMY` стартують зі спільною козацькою реформою, але не
мають власної національної драбини. Держави з руською або русинською первинною
культурою (`primary_culture`) або вже наявною базовою руською реформою (`M1`)
бачать майже всю спільну руську драбину. Винятки позначено як `Kyivan` або
`predecessor`. Це дозволяє регіональній державі розвивати інститути без
обов’язкового існування окремого тегу.

### Повне покриття тегів

| Категорія | Теги |
|---|---|
| Власна national/lineage-система | `KIE`, `KRU`, `CHR`, `HLC`, `VLN`, `PDL`, `UZH`, `LIT`, `PRL`, `ODS`, `ZAZ`, `HET` |
| Спільний козацький старт без окремої драбини | `IZM`, `KHK`, `OKH`, `SMY` |
| Formable-носії успадкованої системи | `VOL`, `UKR` |
| Теги з руською/русинською primary culture у country history | `HET`, `HLC`, `IZM`, `KHK`, `KIE`, `KRU`, `KUY`, `ODS`, `OKH`, `PDL`, `PRL`, `RPS`, `SMY`, `TRV`, `UZH`, `VLN`, `VOL`, `ZAZ` |

Останній рядок не є жорстким whitelist за тегом: культурний gate перевіряє
виключно `primary_culture` (та чинних власників базової реформи `M1`), а не
`accepted_culture` чи `dominant_culture`.

```mermaid
flowchart TB
  U[Unique reform layer] --> N[National / lineage]
  U --> C[Shared Cossack]
  U --> R[Regional Ruthenian]
  N --> NK["KIE/KRU · CHR · HLC · VLN · PDL · UZH"]
  N --> NS["LIT · PRL · ODS · ZAZ/HET"]
  C --> CT["ZAZ · HET · IZM · KHK · OKH · SMY"]
  R --> RT["18 historical primary-culture tags + primary_culture / M1 holder gate"]
  N --> F["VOL/UKR preserve HLC · VLN · PDL origin †"]
```

## Спільні руські та козацькі реформи

| Тір | Реформи |
|---|---|
| `R0 global` | Ванільна `republic_mechanic`. Старе визначення `rip_republic_mechanic` збережено для попередніх збережень. Козацькі механіки надають реформи R1. |
| `R1` | `rip_cossacks_reform` — спільна козацька база без спалення провінцій |
| `M1 regional` | `ruthenian_principality_reform`; `principality_appanage` створюється спеціальним appanage-ефектом |
| `M2` | `elected_assemblies_reform` (`Kyivan`) ≈ `boyar_elite_reform` (`regional`) |
| `M4 regional` | `sacred_regulation_reform` ≈ `patriarch_engagement_reform` |
| `M6 regional` | `assembly_houses_reform` |
| `M7 regional` | `vln_ruthenian_renaissance_reform` |
| `M8 regional` | `merchant_nobility_reform` ≈ `jap_gokaido_reform`; `open_trading_ports_reform` ≈ `thalassocracy_reform`; `vln_magdeburg_rights`, з окремими міськими та інституційними умовами |
| `M9 regional` | `rip_srodna_pratsia_reform` — «Сродна праця». Після прийняття Просвітництва доступна монархіям з основною руською або русинською культурою та її похідними. Дає +1 кандидата в радники й +10% ефективності виробництва. |
| `M10` | `representation_monarchy_reform` (`Kyivan` + Boyar Elite) ≈ `considerable_bloodline_reform` (`regional`) |
| `M11` | `legislative_rada_reform` (`regional`) ≈ `divine_tsyisar_reform` (`predecessor`) |

`merchant_nobility_reform` і `open_trading_ports_reform` перенесено з M7 до
економічного M8: ванільний `jap_gokaido_reform` дає додаткового купця, а
`thalassocracy_reform` поєднує торговельну силу зі знижкою на поліпшення
центрів торгівлі. Це рольові аналоги; кампанійну межу 105% не сертифіковано.

Волинські спільні M7/M8 (`vln_ruthenian_renaissance_reform`, `vln_magdeburg_rights`) не мають окремих блоків
у `000_RIP_names.txt`: вони не повинні перекривати назви держави. Коли одну з них обрано, попередні титульні блоки
з Hetman/HETmanka перестають діяти, і лишається воєводська назва.

```mermaid
flowchart LR
  C["R1 Cossack Host"] --> Z["ZAZ republic paths"]
  C --> H["HET republic path"]
  R["M1 Ruthenian Principality"] --> M2["M2 Assembly ≈ Boyars"]
  M2 --> M4["M4 Sacred Law ≈ Patriarchate"]
  M4 --> M6["M6 Assembly Houses"]
  M6 --> M7["M7 Renaissance"]
  M7 --> M8["M8 Trade / Ports / Magdeburg Rights"]
  M8 --> M9["M9 Srodna Pratsia"]
  M9 --> M10["M10 Representation ≈ Bloodline"]
  M10 --> M11["M11 Rada ≈ Divine Tsyisar"]
```

`ruthenian_principality_reform` більше не накладає на стартовий KIE 25% мінімальної
автономії: її окрема ігрова роль — дешевше керування землями, данина та нижче
бажання свободи від розвитку удільних князівств. На M2 Veche Assemblies дає
територіальне представництво й швидший прогрес реформ ціною `max_absolutism -10`,
тоді як Boyar Rada лишається військово-шляхетською альтернативою. Благословення
патріарха доступне лише православній, російській православній або
греко-католицькій державі, тобто вірі з реальною шкалою Patriarch Authority.

## KIE / KRU

Дев'ять монархічних національних форм стоять на `M1` (шість з них — одна Рада трьох станів під шістьма ідентифікаторами,
по одному на пару «друга за впливом — домінантна фракція»):

- `kyivan_rus_reform`;
- `kyivan_shogunate_reform` — локалізований як Kyivan Seniorate;
- `kyivan_cesarstvo_reform`;
- `rip_rut_tsardom_reform` — перший рівень монархії для `RUT` після рішення про тризуб;
- `ruthenian_factional_empire_reform`;
- `ruthenian_factional_empire_princes_hetmans_reform`;
- `ruthenian_factional_empire_boyars_hetmans_reform`;
- `ruthenian_factional_empire_hetmans_princes_reform`;
- `ruthenian_factional_empire_princes_boyars_reform`;
- `ruthenian_factional_empire_hetmans_boyars_reform`.

Поряд з ними — дві недержавні лінії формування, кожна у два тіри свого типу
уряду. Обидві доступні лише як пряме рішення від KIE (той самий набір
передумов, що й `rus_nation`/`kyiv_factional_ruthenia`: володіння Києвом,
Черніговом і Полоцьком, стабільність, 20 провінцій в `ruthenia_region`) і так
само переводять країну в `KRU`:

- `R1` `kyivan_veche_reform` (віче й обраний посадник) → `kyivan_boyar_republic_reform`
  (постійна рада бояр і купецтва; рішення `kyiv_convene_boyar_council`
  відкриває другий тір, фракції — ванільні `mr_aristocrats`/`mr_traders`/`mr_guilds`);
- `Th1` `kyivan_metropolitanate_reform` (митрополит як світський голова держави,
  вимагає православ'я) → `kyivan_church_synod_reform` (постійний собор
  єпископів; рішення `kyiv_convene_church_sobor` відкриває другий тір).

```mermaid
flowchart TB
  KIE[KIE] -->|decision: Kyivan Rus / factional state| KRU[KRU]
  KIE -->|decision: form Ruthenia| UKR[UKR]
  KIE -->|Seniorate| S["M1 Kyivan Seniorate"]
  KIE -->|Cesarstvo| C["M1 Kyivan Cesarstvo"]
  KIE -->|decision: veche republic| KRU
  KIE -->|decision: metropolitan theocracy| KRU
  KRU --> F1["M1 Princes + Boyars"]
  F1 <-->|annual influence recalculation| F2["M1 Princes + Hetmans"]
  F2 <-->|annual influence recalculation| F3["M1 Boyars + Hetmans"]
  F3 <-->|annual influence recalculation| F1
  KRU --> V1["R1 Kyivan Veche Republic"] --> V2["R1 Kyivan Boyar Rada"]
  KRU --> T1["Th1 Metropolitanate"] --> T2["Th1 Church Synod"]
  KRU --> SR["Shared Ruthenian M2–M11"]
```

Середньовічні KIE/KRU-форми більше не відкривають козацький UI. Постійні
бонуси належать реформам; рішення Seniorate/Cesarstvo дають лише двадцятирічну
інавгураційну нагороду.

Загальне рішення утворення `UKR` доступне не лише київській лінії, а будь-якій
допустимій державі з руською primary culture. Для прямого переходу
`HLC/VLN/PDL → UKR` origin-flag ставиться до `change_tag`, тому національна
західноруська гілка не зникає. Якщо HLC-origin держава утворила `UKR` до
виконання волинської місії, вибір польського або австрійського шляху
відкривається подією одразу після зміни тегу, а не втрачається разом із місією.

## CHR

| Тір | Реформи |
|---|---|
| `R1` | `siversk_veche_reform`; дорога міст: `chr_desna_staple_reform` → `chr_town_union_reform` → `chr_rada_of_lands_reform`; початки інших доріг: `chr_magistrat_rule_reform`, `chr_kanceliaryst_republic_reform` |
| `M1` | `chr_siversk_principality_reform` → `chr_prykaz_tsardom_reform`; `chr_dzhura_corps_reform` → `chr_many_nations_union_reform` |
| `M4/R4` | `chr_vetka_asylum_reform` — прихисток старообрядців на Ветці; видимість `chr_vetka_visible`, умова `chr_vetka_eligible` (після 1653/1666 років); події `rip_vetka.*`, рішення `chr_grant_sloboda_to_old_believers` |
| `M8/R8` | `chr_grain_directorate_reform` — економічна надбудова для всіх трьох доріг |

```mermaid
flowchart LR
  V["R1 Siversk Veche"] --> D["R1 Desna Staple"] --> T["R1 Town Union"] --> R["R1 Rada of Lands"]
  V --> M["R1 Magistrat"] --> P["M1 Principality"] --> TS["M1 Prykaz Tsardom"]
  V --> K["R1 Chancery Republic"] --> J["M1 Dzhura Corps"] --> U["M1 Union of Many Nations"]
  G["M8/R8 Grain Directorate"] -.coexists.- R
  G -.coexists.- TS
  G -.coexists.- U
```

Нагороди незалежності та flavour-подій використовують ванільний
`legitimacy_equivalent`, отже торгове віче не отримує порожню легітимність;
проголошення Great Chernihiv не понижує вже наявний імперський ранг.

## ZAZ / HET

| Тір | ZAZ | HET |
|---|---|---|
| base | `R1` `zaz_cossack_cantons_reform` ≈ `zaz_host_and_state_reform`; `Th1` `zaz_sacred_host_order_reform`; `T1` `zaz_sacred_horde_reform` | `R1` `rip_cossacks_reform` для республіканського маршруту |
| `R2` | `zaz_sich_brotherhood_reform` | `het_starshyna_oligarchy_reform` |
| `R4` | `zaz_orthodox_knighthood_reform` (Knights of the Orthodox Faith; `zaz_holy_patronage_mechanic`) | та сама реформа: HET успадковує її як ZAZ-lineage |
| `R3` | `zaz_kosh_elections_reform` | `het_hetman_for_life_reform` |
| `R6` | `zaz_general_rada_reform` | `het_academy_enlightenment_reform` |
| `R7` | — | `het_regimental_system_reform` |
| `R8` | `zaz_chaiky_trade_reform` | — |
| `R10` | `zaz_free_host_reform` | `het_mazepist_autocracy_reform` (Baturyn Hetman's Court) |
| `R11` | `zaz_last_sich_reform` | `het_collegium_control_reform` |

```mermaid
flowchart TB
  B["R1 Cossack base"] --> C["R1 Cantons"]
  B --> S["R1 Host and State"]
  B --> O["Th1 Sacred Host Order"]
  B --> H["T1 Sacred Horde"]
  C --> Z2["ZAZ R2–R11"]
  S --> Z2
  Z2 -->|decision: form HET; same-tier alternatives remain| H2["HET R2–R11"]
  SUB["ZAZ-lineage subject"] -->|1734+ or institutional readiness| LS["R11 Last Sich"]
  DEP["Republican HET under RUS/MOS"] -->|event: 1722–1727| COL["R11 Little Russian Collegium"]
```

Первинне прийняття `Last Sich` обмежене залежною державою ZAZ-lineage; уже
прийнята реформа self-gate зберігається після здобуття незалежності. Вона не
використовує французькі революційні фракції. `Little Russian Collegium` не є
добровільною звичайною реформою: її накладає історично обмежена подія.
Полкова адміністрація додає власний прихований
`het_regimental_province_administration`; вона більше не конфліктує з
османським pasha-модифікатором і синхронізується при зміні власника провінції.
Формування HET доступне лише PRL або республіканському ZAZ: Sacred Host Order і
Sacred Horde завершують власні теократичну та племінну фантазії. Рішення, що
встановлюють HET-реформи R6/R7 або змінюють вибори, додатково вимагають
республіканського уряду. Старий HET із сакральною реформою на startup повертається
до ZAZ, якщо тег вільний; якщо інший ZAZ уже існує, він одноразово переходить до
республіканської козацької бази без створення дубліката країни.
Startup-міграція замінює старий ключ у наявних HET-збереженнях, не торкаючись
справжніх османських пашаликів.

## HLC та успадкування у VOL/UKR

| Тір | Польський шлях | Австрійський шлях | Спільне |
|---|---|---|---|
| `M1` | — | — | `hlc_galician_voivodeship_reform` |
| `M2` | `hlc_magnate_assembly_reform` | `hlc_centralized_voivodeship_reform` | прямий взаємовиключний вибір |
| `M4` | — | — | `hlc_confessional_dualism_reform` |
| `M4/R4` | — | — | `hlc_stauropegion_brotherhood_reform` (братство Львова тримає церкву; привілей `estate_burghers_hlc_lviv_stauropegion`; потребує Львова й 1586 року або друкарства) |
| `M5` | — | `hlc_military_modernization_reform` | — |
| `M6` | `hlc_galician_sejm_reform` | `hlc_austrian_bureaucracy_reform` | прямий взаємовиключний вибір |
| `M8` | `hlc_merchant_privileges_reform` | — | — |
| `M10` | `hlc_crown_and_sejm_reform` | `hlc_crown_authority_reform` | прямий взаємовиключний вибір |
| `M11` | — | — | `hlc_enlightened_monarchy_reform` |

```mermaid
flowchart LR
  H["HLC M1 Voivodeship"] --> P2["M2 Magnates"] --> P6["M6 Sejm"] --> P10["M10 Crown + Sejm"]
  H --> A2["M2 Centralized"] --> A6["M6 Bureaucracy"] --> A10["M10 Crown Authority"]
  P10 --> V["VOL/UKR with HLC origin †"]
  A10 --> V
  H --> R1["R1 Boyar Republic"] --> R2["R2 Rule of the Great Houses"]
  H --> Th1["Th1 Halych Metropolitanate"]
  Th1 --> Th2["Th2 Synodal Confirmation"]
  Th1 --> Th3["Th3 Lviv Uniate Synod"]
```

Польська M2-гілка навмисно вмикає ванільну систему польських виборів: це
конституційний зв’язок із Річчю Посполитою, а не випадковий імпорт чужого UI.
Власні HLC-бонуси при цьому лишаються видимими без прихованих дублюючих
модифікаторів.

Третій і четвертий форки — `decisions/HLCRepublicPaths.txt`, взаємовиключні
з польським/австрійським через `hlc_has_any_path`
(`common/scripted_triggers/rip_path_state_triggers.txt`). `hlc_boyar_republic_reform`
(R1, `oligarchy_merchant_class_noble_elite`) робить боярську раду виборчим
органом замість дорадчого — реальна опора: бояри неодноразово скидали й
запрошували князів (Володислав Кормильчич, запрошення Андрія Угорського й
Коломана), тема вже центральна для `hlc_boyar_council_mechanic`.
`hlc_boyar_oligarchy_reform` (R2, `republican_virtues`) заглиблює олігархію.
`hlc_halych_metropolitanate_reform` (Th1, `theocratic_leadership`) — окремий,
незалежний від польсько-австрійського розколу шлях, доступний лише
православним/греко-католицьким Галичинам: галицькі князі неодноразово
просили в Константинополя власну митрополичу кафедру з 1303 року.
`decisions/HLCMetropolitanatePaths.txt` додає до Th1 два незалежні один від
одного продовження, кожне у власному слоті реформ (тому й тримається обидва
одночасно): `hlc_halych_synodal_confirmation_reform` (Th2,
`internal_vs_external_mission`) — тому ж 1370-71 тому Патріарха Філофея
Коккіноса, що відновив Галицьку кафедру проти постійних претензій Києва й
Москви на всю руську церкву, після двох попередніх закриттів кафедри (по 1391 році
вона знову занепала, тож реформа є підтвердженням, якого історія не дала);
`hlc_lviv_uniate_synod_reform` (Th3, `education_of_the_state`) — власному
собору Львівської єпархії, що приєднується до унії за єпископа Йосифа
Шумлянського (публічно з 1700, прийнято Римом 1708-09) вже за греко-католицької
релігії, майже століття після Берестя.

## VLN та регіональні інститути

| Тір | Реформа |
|---|---|
| `M1` | `vln_voivodeship_reform` |
| `M2` | `vln_cossack_host_reform` |
| `M3` | `vln_confessional_academy` |
| `M4` | `vln_confessional_reform` |
| `M5` | `vln_black_voivode_legion` — локалізований як Volhynian Court Regiment |
| `M6` | `vln_voivode_council` |
| `M7 regional` | `vln_ruthenian_renaissance_reform` |
| `M8 regional` | `vln_magdeburg_rights` |
| `M9` | `vln_ruthenia_reform` |
| `M10` | `vln_grand_ruthenia_reform`, лише після `rip_vol_grand_ruthenia` |
| `R1` | `vln_sejmik_republic_reform`, окремий шлях через `decisions/VLNRepublicPaths.txt` |
| `R3` | `vln_dietine_instructions_reform`, після `vln_sejmik_republic_reform` |

`VLN → VOL†/UKR†` зберігає волинський lineage. `VLN` тепер стартує з
`vln_voivodeship_reform`, а startup-reconciliation виправляє старі saves.
Renaissance і Magdeburg Rights
винесені до спільного руського файла: їх можуть прийняти інші руські держави,
якщо вони виконують культурні, інституційні та міські умови.
`vln_cossack_host_reform` використовує одну тематичну систему — Cossacks — без
паралельного прусського Militarization UI; військові привілеї натомість знижують
`max_absolutism` на 10. Це свідомо лишається монархічним тіром (M2): реєстрове
військо служило воєводі й короні, а не собі самому.

Республіканський шлях Волині — інша лінія: `vln_sejmik_republic_reform`
розвиває вже наявний магнатський сенат (`vln_magnate_senate_mechanic`) до
виборного інституту, за зразком сеймика сусідньої Речі Посполитої. Стан
`estate_magnates` лишається в цій республіці завдяки
`vln_sejmik_republic_reform`, навіть якщо Волинь раніше не мала
`vln_voivode_council`. За межами монархій доступ визначає перелік реформ,
до якого також внесено боярські реформи Галича.
`vln_dietine_instructions_reform` (R3) додає інструкції сеймика — реальну
практику зв'язування депутатів письмовим мандатом. Теократичного шляху для
Волині немає: Почаївська лавра — пізній (XVI–XVIII ст.) василіанський
монастир-святиня, а не інститут, що очолював цивільне управління
воєводством, тож переконливої опори для окремого уряду немає.

## PDL

| Тір | Дністровсько-кам’янецький | Прикордонно-козацький | Магнатський | Загальний/fallback |
|---|---|---|---|---|
| `M1` | `pdl_steppe_principality_reform` (Dniester Principality) | `pdl_clan_assembly_reform` (Podillian Land Assembly) | `pdl_voivodeship_kingdom_reform` (Royal Voivodeship) | `pdl_frontier_voivodeship_reform` до вибору шляху |
| `M2` | `pdl_palatine_court_reform` | — | `pdl_aristocratic_assembly_reform` | — |
| `M4` | — | — | — | `pdl_religious_tolerance_reform`, після tolerance-path |
| `M5` | `pdl_carpathian_bastion_reform` (`rip_border_watch_mechanic`) | `pdl_frontier_republic_reform` (`cossacks_mechanic`) | — | — |
| `M8` | — | — | `pdl_magnate_republic_reform` ≈ `pdl_magnate_dominion_reform` | `pdl_kamianets_concordat_reform` (Конкордат чотирьох громад; видимість `pdl_concordat_visible`, умова `pdl_concordat_eligible`: PDL або `was_tag = PDL` і Кам'янець 281) |
| `M10` | — | — | `pdl_absolute_dominion_reform` | `pdl_grand_podillia_reform`, після місії |
| `M11` | `pdl_enlightened_voivodeship_reform` | `pdl_revolutionary_republic_reform` (Popular Sovereignty) | — | — |

`pdl_frontier_voivodeship_reform` лишається загальним M1 лише до вибору шляху;
після встановлення одного з трьох path flags його змінює відповідна реформа.
`pdl_voivodeship_kingdom_reform` у магнатському шляху зберігає −10% утримання
штатів, тоді як fallback-прикордонне `pdl_frontier_voivodeship_reform` має
−10% утримання фортець замість нього. Обидві лишають однакові +10% місткості
управління й приросту реформ: це вузьке розрізнення доктрин, а не кампанійна
оцінка сили.

Титули PDL синхронізовані з відповідними реформами; назва `pdl_frontier_republic` додатково вимагає ексклюзивний
`pdl_frontier_path` і саму `pdl_frontier_republic_reform`, а не загальний прапорець вербування козаків.

```mermaid
flowchart LR
  B["M1 Frontier Voivodeship fallback"] -->|one-time lineage decision| D{PDL-origin path}
  D --> C["M1 Dniester Principality → M2 Court → M5 Fortress → M11 Enlightened"]
  D --> F["M1 Land Assembly → M5 Host → M11 Popular Sovereignty"]
  D --> M["M1 Royal Voivodeship → M2 Assembly → M8 Compact/Dominion → M10 Absolute Dominion"]
  G["Subject HLC or VOL"] -->|integration decision; retain PDL| B
  C --> V["VOL/UKR with PDL origin †"]
  F --> V
  M --> V
  P["M4 Tolerance"] -.mission/decision side-path.- C
  P -.mission/decision side-path.- F
  P -.mission/decision side-path.- M
```

Назви `Podillian Land Assembly`, `Dniester Principality` і `Kamianets Fortress
System` замінили степові клани та «карпатську» географію, які не відповідали
Поділлю. Псевдореспубліканські internal ID збережені для saves, але видимі
назви прямо пояснюють, що це конституційні форми монархії. Нова кампанія
починається з fallback-воєводства; рішення шляху одразу замінює M1-реформу.
Startup-ефект робить таку саму звірку для старих збережень. Дипломатичні унії
з підлеглими HLC або VOL інтегрують їх, але лишають державу Поділлям: суверен
не втрачає власну конституцію через прийняття галицької присяги. Збереження,
створені старою версією помилкового переходу `PDL → HLC`, мігрують на startup:
повертаються до PDL, якщо тег вільний, або безпечно нормалізуються до HLC, якщо
інше Поділля вже існує. Якщо такий старий HLC уже встиг сформувати VOL чи UKR,
міграція відновлює PDL-origin без повторної зміни тегу або дерева місій.
Якщо PDL сформувало VOL або UKR до вибору установчого шляху, три взаємовиключні
рішення залишаються доступними саме за PDL-origin; вибраний flag назавжди ховає
решту, а позитивні AI-ваги не лишають такого нащадка на fallback-гілці.
Просвітницький та представницький фінали перенесено з раннього M7 до M11 —
ванільного монархічного тіру поділу влади, де вже стоять enlightened і
revolutionary monarchy-аналоги. Це синхронізує появу реформ з їхніми
Enlightenment/Age of Revolutions умовами, не змінюючи save-сумісні ID.

## UZH

| Тір | Реформа |
|---|---|
| `M1/R1` | `uzh_palanok_captaincy_reform` |
| `M1` | `uzh_komitat_system_reform` |
| `R1` | `uzh_republican_komitat_system_reform` |
| `M4/R4` | `uzh_union_synod_reform`, після постійно зафіксованого успіху церковної унії та не раніше 1646 року |
| `M5/R5` | `uzh_carpathian_captaincy_reform` (Carpathian Captaincy; `uzh_carpathian_captaincy_mechanic`: застави, сіль, опришки), лише UZH або чинний власник |
| `M10/R10` | `uzh_palatial_ruthenian_reform` ≈ `uzh_palatial_rusyn_reform` |
| `M10` | `uzh_palatial_uhro_reform` |
| `R10` | `uzh_palatial_uhro_republic_reform` |
| `M11/R9` | `uzh_carpathian_border_commissariat_reform` |
| `Th1` | `uzh_mukachevo_eparchy_reform` (додано паралельною сесією; див. `RIP_UZH_government_reforms.txt`) |
| `Th2` | `uzh_uzhhorod_seat_translation_reform`, після `uzh_mukachevo_eparchy_reform` |
| `Th3` | `uzh_presov_eparchy_reform`, після `uzh_uzhhorod_seat_translation_reform` та не раніше 1818 року |

```mermaid
flowchart LR
  P["M1/R1 Palanok Captaincy"] --> G{government}
  G -->|monarchy| KM["M1 Komitat Estates"]
  G -->|republic| KR["R1 Republican Komitat Estates"]
  KM -.coexists.- I{identity mission}
  KR -.coexists.- I
  I --> R["M10/R10 Ruthenian Palatial"]
  I --> S["M10/R10 Rusyn Palatial"]
  I -->|monarchy| U["M10 Crown Palatine"]
  I -->|republic| UR["R10 Komitat Palatine Commonwealth"]
  E["1646 union event"] --> F["permanent Synod flag"]
  M["Catholic / Greek Catholic mission outcome"] --> F
  F --> X["M4/R4 Union Synod"]
  X -.coexists.- I
  B["M11/R9 Border Commissariat"] -.capstone.- I
  CC["M5/R5 Carpathian Captaincy"] -.mechanic.- B
  X --> Th1["Th1 Mukachevo Eparchy, 1771"]
  Th1 --> Th2["Th2 Seat Translated to Uzhhorod, 1778"]
  Th2 --> Th3["Th3 Presov Eparchy, 1818"]
```

Palanok тепер описаний як статутна капітанія зі спільним голосом замкових
капітанів і місцевої асамблеї, а не як спадковий уряд. Uhro-Rusyn шлях не
понижує ранг країни і не імпортує прусський militarization UI. Його M10-варіант
дає легітимність, а окремий R10-варіант — республіканську традицію. Palanok
використовує власні партії `states_general_mechanic`, але не позначається як
Dutch Republic; Ruthenian Palatial є місцевим пактом руських депутатів,
прикордонної шляхти й міст та не припускає неіснуючої унії з Польщею або Литвою.
Він має звичайний парламент без англійських парламентських дій та питань.
Партії Паланка використовують лише універсальні бонуси й витрати: соймова
торгова програма послаблює бойовий запал, а капітанські мобілізації підвищують
невдоволення. Обидві мають окремі vanilla-style `*_MECHANIC_TOOLTIP`, тому UI не
показує сирі ключі. Жодна половина механіки не стає no-op у монархії чи республіці.
Перехід від Паланка до комітатів за наявності
`Res Publica` вимагає 70% підтримки Партії капітанів; без DLC умова коректно
відступає, бо самого партійного UI немає. Ця конституційна колонка підтримує
монархію й республіку; зовнішній перехід UZH у теократію приховує її замість
того, щоб силоміць додавати реформу поза теократичними тірами. Монархічний і
республіканський комітат мають окремі save-safe ID, тому R1 не успадковує
консорта, спадкоємця або династичні шлюби. Палацова місія
тепер прямо вимагає завершеного вибору ідентичності, тому її нагорода не може
мовчки завершитися без однієї з трьох реформ M10/R10.
Сам вибір більше не залежить від ще не встановленого identity-flag і не вимагає
чотирьох штучних culture conversions від однопровінційного старту: до нього
рахуються п’ять провінцій релевантних русинських, руських або угро-русинських
культур, а після вибору всі наступні умови вже перевіряють конкретний шлях.
П’ять парламентських місць і два лояльні суб’єкти рахуються ванільними
лічильниками провінцій/суб’єктів, а не `calc_true_if` з одним вкладеним scope.
Rusyn та Uhro-Rusyn identity-гілки приймають і монархію, і республіку та
нагороджують їх через ванільний `legitimacy_equivalent`; федералізація сходиться
після спільного Pannonian Compact, а не вимагає одночасно дві несумісні місії.
Її фінальна урядова нагорода також визначається поточним типом уряду, а не
старим branch-flag, тому зміна конституції не перетворює її на no-op.
Поселення в Альфельді та Банаті тепер приймають культуру обраної ідентичності,
а не завжди повертають провінції до базової `rusyn`. Постійні нагороди спільних
монархічно-республіканських гілок використовують універсальні адміністративні,
дипломатичні та станові модифікатори; урядова валюта лишилася тільки там, де
реформа справді обмежена одним типом уряду. Фінал Rusyn State дає по 150 очок
кожної влади й підвищує лише герцогство до королівства, тому не перетворює
пізню місію на надмірний бонус і не понижує вже створену імперію. Проголосити
цю суверенну державу можна тільки після виходу з підданства.
Руський шлях завершує нейтральний Ruthenian Rite Settlement: православна й
греко-католицька держава доводить 75% Patriarch Authority, католицька — 50 Papal
Influence, а вісім провінцій рахуються за фактичною державною вірою. Нагороди та
подальша подія так само розділяють Patriarch Authority і Papal Influence, тому
жодна з трьох легальних конфесій не отримує порожню валюту.
Та сама PA/Papal parity застосована до ранньої охорони карпатського обряду та
Сремської митрополії. Паланокський Security Congress вимагає шлюбної мережі від
монархії, але від республіки — дипломатичну репутацію або 70 Republican
Tradition; його patronage-подія винагороджує обидва уряди через
`legitimacy_equivalent` і більше не обіцяє неіснуючого рішення.
Угро-русинська гілка допускає два історично різні способи скласти Пожонський
компакт: угоду з живою Угорщиною або регіональний суверенітет над Пожонню та
вісьмома карпатськими провінціями. Фінальна Danubian Ascendancy приймає як
васальний/династичний зв'язок із `HUN`, так і завоювання чи успадкування Пешта,
Пожоні та п'ятнадцяти карпатських провінцій.

Успішний результат унії в події або католицькій/греко-католицькій гілці місії ставить постійний
flag. Сама подія обмежена православною, католицькою та греко-католицькою
державою, тому інші християнські конфесії не отримують синод, прив'язаний до
Риму й візантійського обряду. Після 1646 року flag назавжди тримає M4/R4 доступним; якщо результат
настає вже після цієї дати, реформа одразу додається лише монархії або
республіці. Одноденна прихована compatibility-подія переносить активні старі
модифікатори Concord/Old Rite у постійні outcome-flags. Вона також замінює у
старих республіканських saves спільні Komitat/Uhro ID на нові R-only варіанти,
навіть якщо UZH уже сформував інший тег і зберіг самопідтримувану реформу.

Єпархіальна теократія (`Th1` `uzh_mukachevo_eparchy_reform`) отримала два
подальші тіри на зразок галицького `hlc_halych_metropolitanate_reform`: кожен
у власному слоті `reform_levels` (`common/governments/00_governments.txt`),
тому обидва тримаються одночасно, а не заміняють Th1. Перед додаванням
перевірено хронологію: сам грант Th1 (`decisions/UzhEparchyPath.txt`,
`uzh_road_of_the_eparchy`) уже вимагає `is_year = 1771` — реальну булу Eximia
Regalium Principum, що звільнила Мукачівську єпархію від латинської юрисдикції
Егера (це вже в англійському описі реформи: «Freed from Eger's tutelage»).
Боротьба єпископа Василя Тарасовича за ту саму юрисдикційну незалежність 1646
року, отже, передує власному гейту Th1 і не може стати пізнішим тіром без
того, щоб зробити Th1 недосяжним раніше за нього. Замість того, щоб знову
відкривати щойно відновлений Th1, обидва нові тіри прив'язані до реальних,
пізніших розділів тієї самої кафедри: `Th2` `uzh_uzhhorod_seat_translation_reform`
— перенесення осідку й канцелярії з Мукачівського замку до самого Ужгорода
за єпископа Андрія Бачинського (1772–1809), що 1778 року заснував там
семінарію; `Th3` `uzh_presov_eparchy_reform` — виділення 1818 року Пряшівської
єпархії для північних русинських парафій з території самого Мукачева (не
друга унія, а розрослена кафедра, якій замало однієї канцелярії).

## PLT

| Тір | Реформа |
|---|---|
| `M4` | `plt_sophian_autonomy_reform` (Північна Софійська автономія; `plt_ancient_nomocanon_mechanic`; видимість `plt_sophian_visible`: PLT, `was_tag = PLT` або Полоцьк 275 як столиця білоруської держави) |

Реформу додано комітом 855fdd80 разом із чотирма іншими «віри та кордонів»; гейти й числа не змінювалися, змінено лише реєстрацію в карті й покритті.

## LIT

| Тір | Реформа |
|---|---|
| `M1` | `grand_duchy_reform`; фінал суперечки: `lit_union_of_two_nations_reform` ≈ `lit_separate_crown_reform` |
| `M2` | `lit_pany_rada_reform` |
| `M3` | `lit_ruthenian_chancery_reform` |
| `M4` | `lit_confessional_guarantee_reform` |
| `M5` | `lit_boyar_levy_reform` |
| `M6` | `lit_grand_diet_reform` |
| `M7` | `lit_statute_reform` |

```mermaid
flowchart LR
  G["M1 Grand Duchy"] --> Q{Union question}
  G --> L["M2–M7 Lithuanian ladder"]
  Q --> U["M1 Union of Two Nations"]
  Q --> S["M1 Separate Crown"]
  Q -->|defer: both endpoints stay open| Q
  U --> L
  S --> L
```

`grand_duchy_reform` є навмисним version-sensitive override ванільного ID і
має повторно звірятися після зміни підтримуваної версії EU4.

Унія й Великий сейм виключають одне одного — див. «Взаємовиключність асамблей».

## PRL / ODS

### PRL

| Тір | Реформа |
|---|---|
| `M1` | `prl_ancient_principality_reform` |
| `R1` | `prl_regimental_republic_reform`, після місії та окремого конституційного рішення |
| `M4` | `prl_episcopal_authority_reform` |
| `M5` | `prl_border_fortress_reform` (`rip_border_watch_mechanic`) |
| `M7` | `prl_treaty_diplomacy_reform` |
| `M8` | `prl_chernozem_economy_reform` |

Спільні дипломатичні місії та дві події ради винагороджують монархічний і
республіканський шляхи через `legitimacy_equivalent`. Left-Bank Hegemony лише
підвищує герцогство до королівства й не може понизити вже створену імперію.

### ODS

`odesa_trade_republic_reform` стоїть на `R1`.

```mermaid
flowchart LR
  E["1794–1805 release event"] --> O["ODS R1 Trade Republic"]
  F["Global Trade + capital in developed Hajibey + CoT + marketplace"] --> O
```

Альтернативне рішення обмежене державою з самостійною дипломатією — незалежною,
данником або учасником культурної сфери — не більш ніж із десятьма містами.
Тому велика імперія чи звичайний васал не може безкоштовно перетворитися на
міську республіку лише заради бонусів. Її торгові міста створюються сучасною
реформою `trading_city`, а не несумісним ключем legacy-системи.

## Досяжність і рідкісні механіки

| Реформа або система | Реальне джерело | Оцінка |
|---|---|---|
| `assembly_houses_reform` | культурний Ruthenian gate, `M6` | виправлена source-unreachable реформа |
| PDL/VLN base reforms | country history + startup reconciliation | доступні у новій грі й старих saves |
| `chr_grain_directorate_reform` | економічний `M8/R8` поверх будь-якої CHR-дороги | не перекривається базовим Вічем |
| `uzh_union_synod_reform` | 1646+, постійний outcome-flag від події або католицької місії; active старі modifiers мігрують за день | історичне джерело більше не зникає разом із тимчасовим modifier |
| `zaz_last_sich_reform` | залежний ZAZ-lineage; 1734+ або рання institutional readiness | навмисно вузька пізня альтернатива, не лотерея для випадкового васала |
| `het_collegium_control_reform` | event 1722–1727 для республіканського HET під `RUS/MOS` | навмисно накладений зовнішній контроль, а не «корисний» добровільний вибір |
| `odesa_trade_republic_reform` | release event 1794–1805 або рішення вільного порту після Global Trade | має історичне й sandbox-джерело |
| HLC foundational path after early `UKR` | post-formation event, якщо origin є, а path ще не обрано | місійний swap більше не робить всю HLC-драбину недосяжною |
| PDL foundational path after early `VOL/UKR` | три взаємовиключні рішення за `west_ukraine_pdl_origin_country` | гілка доступна гравцю й AI навіть після раннього формування нащадка |
| PDL Enlightened/Popular finals | свіжий вибір на `M11` після Enlightenment/Age of Revolutions | пізня умова більше не захована на вже пройденому `M7` |
| HLC/VLN/PDL capstones | path/mission flags, що переживають `VOL/UKR` | винагорода за завершену lineage-гілку, а не випадковий global pick |

### Взаємовиключність асамблей

- У монархії M1-форми `ruthenian_factional_empire_reform` та п'ять її варіантів,
  `uzh_palanok_captaincy_reform` і `lit_union_of_two_nations_reform` не
  складаються з ванільною `states_general_reform`. Їхні власні фракції,
  капітанський сойм або Панська рада вже займають цей інституційний простір.
- Ті самі особливі M1-монархії, а також `representation_monarchy_reform`,
  `hlc_crown_and_sejm_reform`, `vln_grand_ruthenia_reform`,
  `uzh_palatial_ruthenian_reform` і `legislative_rada_reform` не складаються з ванільними
  `parliamentary_reform` та `assembly_houses_reform`.
- `lit_grand_diet_reform` (M6, сейм Великого князівства, що «сидить окремо від сейму
  Корони») стоїть у тому самому наборі, що й `lit_union_of_two_nations_reform`
  («один сейм»): інакше Литва тримала б унію разом з окремим сеймом, тобто два
  парламенти. Рішення `lit_hold_the_union_on_our_terms` додає унію скриптом, тому
  перед цим знімає `lit_grand_diet_reform`; результат не залежить від того, чи рушій
  звіряє скриптове `add_government_reform` з `exclusive_reforms` (у грі не перевірено).
- У республіці R1-віче та асамблеї CHR (`siversk_veche_reform`,
  `chr_desna_staple_reform`, `chr_town_union_reform`,
  `chr_rada_of_lands_reform`, `kyivan_veche_reform` і капітанський сойм
  `uzh_palanok_captaincy_reform`) не можуть триматися разом із R6
  `parliamentary_reform`/`zaz_general_rada_reform` або парламентською
  `uzh_palatial_ruthenian_reform` на R10. Це не прибирає потрібне окреме
  співіснування `uzh_union_synod_reform` із палацовою гілкою UZH.

## Чому гілки дають різний геймплей

| Система | Відчутний вибір |
|---|---|
| Спільна руська | рада/представництво проти боярської спадковості й сакралізованої влади; міські права потребують реальних культурних та інституційних умов |
| CHR | торгова федерація міст, наказна монархія або військово-службова унія; Зернова дирекція є окремим економічним шаром |
| HLC | польська договірно-виборна модель проти централізованої канцелярської моделі; однакові тіри роблять це справжнім взаємовиключним вибором |
| PDL | фортеці й адміністрація Дністра, козацьке представництво або магнатська концентрація влади; кожен шлях замінює M1 і веде до інших тірів |
| ZAZ/HET | вільна Січ і виборність проти інституціоналізації полків, академії та гетьманського двору; залежність може відкрити драматичні, але не безкоштовні фінали |
| UZH | довготермінова виборна капітанія, комітат та три пізні ідентичності без випадкового Dutch/British/Prussian UI; середня Карпатська капітанія дає прикордонні накази (застави, сіль, опришки) замість найму полків |
| LIT | союзна або окрема корона, після чого рада, руська канцелярія, конфесійна гарантія, сейм і Статут складаються у послідовну державну модель |
| PRL/ODS | рання князівська чи полкова конституція для Переяслава; пізня компактна чорноморська торгова республіка для альтернативної кампанії |

## Перевірені інваріанти

- 135 унікальних definition-ID; дублів немає.
- Кожен definition-ID присутній у government registration; навмисні
  багатотипові реформи — сумісні UZH-форми та CHR Grain Directorate.
- `assembly_houses_reform` більше не є source-unreachable.
- Нагороди рангу Great Chernihiv, загального Cossack Host і PRL Hegemony
  використовують ванільний exact-rank gate та не понижують імперію до королівства.
- HLC/VLN/PDL-origin зберігається після формування `VOL` і прямого формування
  `UKR`; HLC-початковий branch selector відновлюється після раннього `UKR`, а
  старі назви flags `rip_vol_origin_*` лишено для сумісності saves.
- Усі модові `change_tag`-рішення спершу міняють дерево місій, а потім
  викликають ванільний `on_change_tag_effect`, як вимагає контракт 1.37.5.
- PRL-origin формування `HET` переводить монархію у республіку; теократичний і
  племінний ZAZ-фінали не насильно переводяться у HET-драбину.
- Первинне прийняття `Last Sich` обмежене ZAZ-lineage subject, а ODS має два
  реальні джерела.
- Бонуси реформ показані без прихованих постійних дублюючих модифікаторів VLN/HLC.
- HET полковий province-layer використовує namespaced modifier і не залежить
  від vanilla Ottoman on-actions; старі saves мігрують на startup.

Гетьманська база: `rip_hetman_cossacks_reform` (R1), окрема від Запорожжя; шкала старшини та гетьмана.
