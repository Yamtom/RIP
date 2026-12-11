# Місії білоруських і поліських тегів: проєкт

Поліську частину реалізовано. Чинні файли й перевірки описано у
[звіті про кампанії шести тегів](REGIONAL_CAMPAIGNS_IMPLEMENTATION.uk.md).
Нижче збережено вихідний проєкт станом на 28 листопада.

Стан на 28 листопада 2026 року, гілка від `main` (`c9b207b7`). Це **проєкт**: жодного
скрипту, локалізації чи історії провінцій не змінено, у грі нічого не запускали.
Усе про чинний стан отримано з файлів мода та встановленої EU4 1.37.5.

Приводом стала асиметрія з [наративного аудиту](NARRATIVE_AND_LOCALISATION_REVIEW_20261127.uk.md):
південні й західні держави мають глибоку драматургію, а білоруські теги спираються
переважно на ідеї та один спільний файл подій. Аудит називає сильною стороною мода
державу, показану через суперечку людей за конкретне право. Тому кожне запропоноване
дерево тримається на одному такому праві.

## 1. Коротко

| Дерево | Теги | Місій на тег | Суперечка за право | Файл |
|---|---|---|---|---|
| Двинське й сожське (чинне, доповнене) | `VTB`, `MSK`, `MSL` | 12 | воєвода «по волі землі»; хто ставить суддю; чи їде вотчина за князем | `missions/Belarus_Missions.txt` |
| Білоруське (чинне, доповнене) | `BLR` | 13 | якою мовою писар веде земські акти | `missions/Belarus_Missions.txt` |
| Поліське (нове) | `RPS`, `TRV` | 11 | хто дає єпископську катедру (`TRV`); кому лишаються борті, озера й боброві гони (`RPS`) | `missions/Polesia_Missions.txt` |

Разом: 21 нова місія, 11 чинних зі зміненими зв'язками, умовами чи нагородами, 6 нових подій
із вибором, 21 новий модифікатор, 117 нових ключів локалізації (розділ 7).

## 2. Що теги мають зараз

### 2.1. Походження тегів і поява в кампанії

На 1444.11.11 жоден із шести тегів не володіє провінціями. Визначення — у
`common/country_tags/01_countries.txt`, історія — у `history/countries/`.

| Тег | Столиця | Ядра в історії провінцій (власник 1444) | Як з'являється |
|---|---|---|---|
| `RPS` (Polishchuks) | `278` | немає | лише рішення `polesian_nation`: технологія 10, ядра `1941`, `4115`, `278`; ранг 2, культура стає `ruthenian` |
| `TRV` (Turov) | `1941` | `1941` (`KIE`), `4115` (`LIT`) | лише звільнення держави власником ядер |
| `MSK` (Minsk) | `276` | `276`, `4545` (`LIT`) | звільнення; `rip_seat_become_msk` |
| `VTB` (Vitebsk) | `771` | `771`, `4242` (`LIT`) | звільнення; `rip_seat_become_vtb` |
| `MSL` (Mstislavl) | `4246` | `4246` (`LIT`) | звільнення; `rip_seat_become_msl` |
| `BLR` (Belarus) | `276` | немає | лише рішення `belarus_nation`: технологія 15, сім ядер (`275`, `771`, `276`, `1941`, `278`, `4115`, `4246`); ранг 3 |

`rip_capital_loss_triggers.txt` свідомо не включає `TRV`: коментар посилається на
Траванкор. У встановленій 1.37.5 тега `TRV` у `common/country_tags` немає, є лише
ключ локалізації `TRV` («Travanacore»), який мод уже перекриває своїм «Turov».
`RPS` до таблиці осідків не входить, бо його не названо за містом. Автор вирішив `TRV`
до таблиці додати (розділ 10, пункт 6); це ще не зроблено.

### 2.2. Ідеї, реформи, рішення

- **Ідеї** (`common/ideas/01_<тег>_ideas.txt`) є в усіх шести:
  `RPS` — болота й оборона (+25% і +15% обороноздатності, −15% облоги);
  `TRV` — Дреговичі, єпископія, річкова флотилія (морські бонуси без виходу до моря);
  `MSK` — перехрестя шляхів, Магдебурзьке право, Немига;
  `VTB` — двинська торгівля, Магдебурзьке право, віротерпимість;
  `MSL` — прикордонна фортеця; `BLR` — спадок Великого князівства.
- **Реформи.** Прямих реформ під жоден із шести тегів немає. Крім того,
  `ruthenian_reform_eligible` не містить білоруських культур, тож `MSK`, `VTB`,
  `MSL` і `BLR` з білоруською культурою не бачать і русинської сім'ї реформ (виняток —
  держава, що вже тримає `ruthenian_principality_reform` чи подібну).
- **Рішення**, прив'язані саме до цих тегів, — лише три формування
  (`decisions/PolesianBelarusianNations.txt`) і три переходи після втрати осідку
  (`decisions/RIP_CapitalLoss.txt`).

### 2.3. Події

`events/RIP_shared_belarus_PolesianBelarus.txt`:

| Подія | Теги в тригері | Зміст | Зауваження |
|---|---|---|---|
| `.1` | `RPS`, `TRV`, русинська культура | болотна тактика | |
| `.2` | `PLT` | Полоцька академія | паралельна сесія переробляє на спір про призначення вчителів |
| `.3` | `PLT`, `MSK`, `TRV`, `VTB`, `MSL` | рух за єдність | дає **постійні** претензії на всі білоруські провінції, не лише сусідні; звуження вирішено (розділ 10, пункт 9) |
| `.4` | `MSK` | мінський ярмарок | |
| `.5` | `TRV` | туровська єпископія | |
| `.6` | `VTB` | двинська торгівля | **пише в `1934` (Lucania, Італія)** |
| `.7` | `MSL` | прикордонна сутичка | **ставить `fortified_border` на `2400` (Hsipaw, Бірма)** |
| `.8` | `BLR`, `PLT`, `MSK` | спадок Великого князівства | |
| `.9` | `RPS`, `TRV` | лісовий промисел | |
| `.10` | `MSK`, `VTB`, `MSL`, `BLR` | Магдебурзьке право | |
| `.20` | `BLR` | «питання назви» | у `HEAD` ніхто не запускає; у робочій копії основної теки подію вже видалено |

Дві помилкові провінції є і в `HEAD`, і в незакоміченій копії основної теки
(звірено 28.11). Їх варто виправити окремо: ймовірно `771` замість `1934` і
`4246` замість `2400`, але це рішення редактора подій.

Інші події з цими тегами: `raid_mechanics.1` (`RPS`) і `.43` (`RPS`, `TRV`, русинська
культура), `uniate_church.1` (`RPS`), `appanage_principalities.1` (`MSL`).

### 2.4. Власні місії

> Оновлення 11 грудня: таблиця нижче фіксує стан під час огляду. Полісся й Турів
> уже мають власні серії в колонках 2–4; діаспора за колоніальних умов
> додається під ними з рядка 5. Актуальна схема — у
> [описі діаспори](KYIV_MISSION_HISTORICAL_CONTEXT.uk.md#розташування-діаспори-11-грудня-2026-року).

Перевірено програмно: для кожного тегу обчислено `potential` усіх серій ванільних і
модових `missions/` (скриптовані тригери розгорнуто, DLC увімкнено й вимкнено).
Нерозв'язаними лишилися тільки серії Британії, Персії та татарсько-монгольські, які
цих тегів не стосуються.

| Тег і стан | Власні серії | Ванільні успадковані | Видно гравцеві |
|---|---|---|---|
| `VTB`, `MSK`, `MSL` (ранг 1) | `Belarus_Missions.txt`: колонка 1 (3 місії тега), колонки 2–3 спільні (4 і 3) | `administrative_missions` (колонка 4), `gen_europe` (колонка 5) | 10 + 5 + 2 = 17 |
| `BLR` (білоруська культура) | 4 колонки по 3 місії | `gen_europe` | 12 + 2 = 14 |
| `TRV` (ранг 1) | **немає** | 3 серії по 5 з `00_Generic_missions.txt` + `gen_europe` | 17 |
| `RPS` (ранг 2 після формування), `TRV` ранг 2 | **немає** | `gen_europe`; загальні колонки 2–4 витіснено діаспорою | 2 + 15 |

Ванільні файли `00_Generic_missions.txt` і `01_Generic_European_Missions.txt` — це все,
що теги успадковують; власних ванільних серій у них немає (`TR_Russian_Minors_Missions.txt`
у моді виключає лише `PLT`). Коментар ванільного файла: серія без `generic = yes` у тій
самій колонці перекриває загальну. Із цього випливає неочевидна вада: **сформоване
Полісся бачить у колонках 2–4 тільки місії діаспори на рядках 24–32**
(`zzzz_RuthenianDiaspora_Missions.txt` відкрита будь-якій державі русинської культури
рангу 2+), а над ними порожньо. Те саме станеться з `TRV` після підвищення рангу.
У грі це не перевірено. Білоруську культуру з діаспори виключено свідомо
(`rip_diaspora_triggers.txt`); `BLR` із русинською культурою отримує діаспору під своїм
деревом.

### 2.5. Вади чинних білоруських місій

- Жодна з 28 місій `Belarus_Missions.txt` не запускає події, не ставить прапорця і не
  пропонує вибору: це лінійні перевірки будівель, армії та володіння.
- `blr_minor_free_banner` дає претензії на 7 провінцій, `blr_minor_white_ruthenia` —
  на 5. У дерева Полоцька (`tests/check_plt_missions.py`) норма — не більше чотирьох на
  нагороду; чинне білоруське дерево її не тримає (прийняте виправлення — розділ 5.4).
- `blr_unified_diet` (колонка 2, ряд 3) вимагає `blr_confessional_peace` з колонки 4:
  стрілка йде через колонку, а не в сусідню.
- `msl_eastern_watch` вимагає лише повної армії й половини людських ресурсів і видає той
  самий `mstislavl_border_guard`, що й подія `.7` (подія після цього не спрацює).
  Умову прийнято посилити (розділ 5.3); спільний модифікатор лишається.
- `blr_minor_diplomatic_terms` закривається двома будь-якими союзами (прийняте
  виправлення — розділ 5.4).

## 3. Порівняння з деревами CHR, UZH і PDL

| Показник | `CHR` | `UZH` | `PDL` | `VTB`/`MSK`/`MSL` | `BLR` | `PLT` | `RPS`/`TRV` |
|---|---|---|---|---|---|---|---|
| Місій у файлах | 65 | 52 | 27 | 10 на тег | 12 | 13 | 0 |
| Видно на одному шляху | 57 | 42–43 | 25–27 | 10 | 12 | 13 | 0 |
| Найнижчий ряд | 14 | 13 | 6 | 4 | 3 | 5 | — |
| Гілки | дипломатія / застави | три шляхи самоназви | галицька серія, коли існує `HLC` | немає | немає | немає | — |
| Події, які запускають місії | 7 | 15 | 2 | 0 | 0 | 0 | — |
| `set_country_flag` у нагородах | 14 | 47 | 5 | 0 | 0 | 0 | — |
| Події, прив'язані до тега | 82 | 42 | 81 | 3–4 | 3 | 5 | 5 |
| Рішення, гейтовані тегом | 16 | 5 | 14 | 0 | 0 | 0 | 0 |
| Реформи з прямим гейтом тегом | 2 | 13 | 0 | 0 | 0 | 1 (через тригер) | 0 |

Метод: події — файли з префіксом `RIP_<ТЕГ>_` або тригер `tag = <ТЕГ>`; рішення —
`potential`, що позитивно згадує тег. Опосередковані гейти не враховано, тож числа
`CHR`, `UZH`, `PDL` — нижня оцінка.

Висновок: `PDL` має глибину без гілок завдяки п'яти тематичним колонкам, а `UZH` і
`CHR` — завдяки виборам, які мають наслідки далі по дереву. Для малих держав
реалістична ціль — рівень `PLT`/`PDL`: 11–13 місій плюс **один** вибір, який читає
кінцева місія тієї самої колонки. Гілкових серій не пропонується: вони дорогі в
перевірці й ламають складання колонок.

## 4. Спільні правила проєкту

### 4.1. Будова суперечки

1. Місія другого ряду (у `BLR` — першого) запускає подію з двома відповідями. Обидві
   щось коштують: лояльність стану, адміністративну чи дипломатичну силу,
   легітимність.
2. Відповідь ставить прапорець країни.
3. Нижча місія тієї самої колонки видає модифікатор за прапорцем. Для
   взаємовиключних варіантів — окремі блоки `if` зі взаємними `limit`, без
   `else_if` (в 1.37.5 виміряно, що `add_opinion` у `else_if` губиться).
4. Якщо прапорця немає (у збереженні нижчу чинну місію виконано до оновлення, тож
   подія не спрацювала), діє перший варіант: окремий `if` із `NOT` обох прапорців.

### 4.2. Норми нагород

Виміряно на деревах `CHR`, `UZH`, `PDL`, `PLT` і чинному білоруському: модифікатор
місії зазвичай має 2–3 ефекти; медіани — `local_defensiveness` 0,2,
`trade_efficiency` і `production_efficiency` 0,1, `global_autonomy` −0,05,
`stability_cost_modifier` −0,1; тривалість у малих деревах 7300 днів.

| Щабель | Нагорода | Тривалість |
|---|---|---|
| Корінь колонки | дрібна разова нагорода (5–10 престижу чи традиції, 25–50 монаршої сили) з модифікатором або сам модифікатор | провінційний — постійно, країнний — 7300 днів |
| Середина | подія з вибором або модифікатор країни з 2 ефектами в межах медіан | 7300 днів |
| Розв'язка суперечки | модифікатор за прапорцем | постійно, у `BLR` 9125 (там уже чотири постійні) |
| Територія | лише `add_claim = ROOT` із захистом `is_core`/`is_claim`, не більше 4 провінцій, без власної столиці | тимчасово |

Жодне нове значення не перевищує найбільшого з тих, що вже є в скриптах `common/`
мода (перевірено програмно). Постійних претензій немає. Оборонних бонусів країни для Полісся не додано: ідеї `RPS` уже дають +40%.

### 4.3. Ряди й стрілки

Ряди без дірок, один корінь на колонку, стрілка спускається на один ряд колонкою
батька; міжколонкова стрілка — лише в сусідню колонку на один ряд. Дерева закінчуються
не нижче п'ятого ряду, тож діаспора (ряд 24+) їх не зачіпає. Порядок файлів: новий
`Polesia_Missions.txt` сортується після `PLT_Polotsk_Missions.txt` і перед `zzz*`.

### 4.4. Тексти

[Глосарій](STYLE_GLOSSARY.md), розділ 3 (названа установа, одне-два речення, варіанти —
голос ради, претензія — голос двору) і розділ 3b (минуле лише прожите кампанією;
опис розповідає, підказка пояснює). **Увага:** розділ 3b поки є лише в незлитій гілці
`Clod/muscovy-novgorod-churches-542948` (`be4661ca`), а правило «можливе — умовним
способом, без ярлика альтернативної історії» — лише в незакомічених змінах основної
теки. Чернетки в розділі 7 тримаються обох.

Наслідок для описів: дати після 1444 року в ігрових текстах не називаються, бо
кампанія могла їх не прожити. Історичні опори записано тут, у проєкті. Підказки
називають провінції через `[771.GetName]`: назви на карті залежать від культури
власника (`278` у білоруського власника зветься Palessie, а `4537` — Navahrudak у
білоруського й Novhorodok у руського).

## 5. Дерева

Позначки джерельної опори: **Д** — право чи установа засвідчені джерелом; **І** —
наше тлумачення засвідченого факту; **АІ** — альтернативна історія (суверенна держава,
чий вибір і наслідки вигадані). Суверенні держави всіх шести тегів — альтернативна
історія (Мстиславський уділ під Литвою справді існував ще в першій третині XVI ст.,
але незалежним не був); позначка нижче стосується опори самої суперечки.

### 5.1. `VTB`: хто посилає воєводу

**Суперечка.** Вітебська земля вимагає воєводу «по старому» й «по їх волі»: якщо
городяни скаржаться на нього, їм дають іншого, а прибувши, він присягає нікого не
карати без законного розгляду. Це артикул 21 [привілею 16 липня 1503 року](https://be.wikisource.org/wiki/%D0%9F%D1%80%D1%8B%D0%B2%D1%96%D0%BB%D0%B5%D0%B9_%D0%92%D1%96%D1%86%D0%B5%D0%B1%D1%81%D0%BA%D0%B0%D0%B9_%D0%B7%D1%8F%D0%BC%D0%BB%D1%96)
(**Д**, список XVI ст.). 1528 року городяни скаржилися Сигізмунду I на воєводу Івана
Сапігу, і той заборонив запроваджувати нові тягарі
([Вітебська енциклопедія](https://evitebsk.com/wiki/%D0%92%D0%B8%D1%82%D0%B5%D0%B1%D1%81%D0%BA%D0%BE%D0%B5_%D0%BF%D1%80%D0%B0%D0%B2%D0%BE), вторинне).
Друга половина колонки — міський суд: Магдебурзьке право 1597 року, втрачене після
вбивства архієпископа Йосафата Кунцевича 12 листопада 1623 року (декрет і вирок
комісії — січень 1624; близько двох десятиліть міські справи вів земський суд) і
відновлене 1641 року
([стаття 2025 року](https://www.journals.vu.lt/lietuvos-istorijos-studijos/en/article/view/45669),
прочитано анотацію, дата декрету — з пошукового переказу;
[Vitebsk](https://en.wikipedia.org/wiki/Vitebsk),
[Kuntsevych](https://en.wikipedia.org/wiki/Josaphat_Kuntsevych), **Д**). Місія не
відтворює вбивства: в альтернативній кампанії питання лишається в тому, чий суд.

| Ряд | Ключ | Умова | Нагорода | Опора |
|---|---|---|---|---|
| 1 | `vtb_dvina_tolls` (чинна) | `771` у власності, розвиток 14 | без змін | І |
| 2 | `vtb_voivode_by_will` (нова) | `771` у власності, `stability = 1`, `is_at_war = no` | подія `rip_blr_rights.1` | Д |
| 3 | `vtb_guild_charters` (чинна, тепер вимагає ряд 2) | торгова будівля й майстерня в `771` | без змін | І |
| 4 | `vtb_town_court` (нова) | `adm_tech = 12`, суд чи ратуша в `771` | на `771`: `blr_vitebsk_land_court` або `blr_vitebsk_castle_court` за прапорцем; міщанам +5 | Д + АІ |
| 5 | `vtb_baltic_outlet` (чинна, тепер вимагає ряд 4) | порт або дружня Рига (`38`) | без змін | І |

Варіанти `rip_blr_rights.1`: **a** — «земля обирає»: `rip_vtb_voivode_by_will`,
`add_adm_power = -25`, шляхті +10, міщанам +5. **b** — «печатка князя»:
`rip_vtb_voivode_of_prince`, +25 адміністративної сили, 5 легітимності чи її
еквівалента, шляхті −10.

### 5.2. `MSK`: хто ставить суддю в Мінську

**Суперечка.** Привілей Олександра Ягеллончика, виданий у Вільні 14 березня 1499
року, перевів Мінськ на магдебурзьке право
([архівний портал Білорусі](https://archives.gov.by/home/tematicheskie-razrabotki-arhivnyh-dokumentov-i-bazy-dannyh/istoricheskie-sobytiya/arhivnye-dokumenty-i-materialy-6/yuridicheskie-osnovy-upravleniya-belorusskimi-zemlyami-v-xiv-xviii-vekah-4/yuridicheskie-dokumenty-dejstvovavshie-na-belorusskih-zemlyah-v-period-stanovleniya-i-razvitiya-velikogo-knyazhestva-litovskogo-russkogo-zhemojtskogo/privilej-aleksandra-yagellona-velikogo-knyazya-litovskogo-na-magdeburgskoe-pravo-gorodu-minsku));
на чолі міста став війт, якого призначав великий князь
([стаття про магдебурзьке право в Мінську](https://cyberleninka.ru/article/n/magdeburgskoe-pravo-v-g-minske/pdf)).
Обидві опори бачені лише в пошукових переказах: сторінка архіву не відкрилася (**Д** з
цією обмовкою). Трибунал Великого князівства (1581) сідав у
Вільнюсі й по черзі в Мінську та Новогрудку, а суддів обирали на сеймиках
([Lithuanian Tribunal](https://en.wikipedia.org/wiki/Lithuanian_Tribunal), **Д**).
Спільне питання обох — **хто ставить суддю**: двір чи ті, кого судитимуть. Кандидати
від міщан на війтівство — наша вигадка (**І/АІ**).

| Ряд | Ключ | Умова | Нагорода | Опора |
|---|---|---|---|---|
| 1 | `msk_nemiga_burghers` (чинна) | `276` розвиток 14 | без змін | І |
| 2 | `msk_svislach_workshops` (чинна) | торгова будівля й майстерня в `276` | без змін | І |
| 3 | `msk_voit_charter` (нова) | `adm_tech = 10`, `276` у власності з розвитком 17 | подія `rip_blr_rights.2` | Д |
| 4 | `msk_crossroads_capital` (чинна, тепер вимагає ряд 3) | столиця, суд, стабільність 1 | без змін | І |
| 5 | `msk_tribunal_sessions` (нова) | `adm_tech = 12`, стабільність 1, суди чи ратуші в 3 провінціях і (`4537` у себе чи в підданого або `276` з розвитком 20) | 10 престижу; `blr_minsk_prince_bench` або `blr_minsk_elected_bench` за прапорцем | Д + АІ |

Варіанти: **a** — «призначає князь»: `rip_msk_voit_of_prince`, +25 адміністративної
сили, міщанам −10. **b** — «пропонують міщани»: `rip_msk_voit_of_burghers`, міщанам
+10, −25 адміністративної сили.

### 5.3. `MSL`: чи їде вотчина за князем

**Суперечка.** Перший мстиславський князь у літописах — Семен-Лінгвеній Ольгердович
(під 1386 роком). Останній удільний, Михайло Іванович, у війні з Москвою двічі
переходив на її бік і двічі вертався; його син Федір 1526 року пішов на службу до
Москви ([ЕСБЕ](https://ru.wikisource.org/wiki/%D0%AD%D0%A1%D0%91%D0%95/%D0%9C%D1%81%D1%82%D0%B8%D1%81%D0%BB%D0%B0%D0%B2%D1%81%D0%BA%D0%B8%D0%B5_%D0%BA%D0%BD%D1%8F%D0%B7%D1%8C%D1%8F),
енциклопедія 1897 року, **Д**). Юридичної норми «право від'їзду з вотчиною» для цього
випадку знайти не вдалося: постановка питання — **І**. Магдебурзьке право Мстиславль
отримав 1634 року, місто було осідком воєводства
([Mstsislaw](https://en.wikipedia.org/wiki/Mstsislaw), **Д**).

| Ряд | Ключ | Умова | Нагорода | Опора |
|---|---|---|---|---|
| 1 | `msl_sozh_bulwark` (чинна) | людські ресурси 4 або фортеця в `4246` | без змін | І |
| 2 | `msl_prince_and_patrimony` (нова) | `4246` у власності, `is_at_war = no`, `prestige = 10` | подія `rip_blr_rights.3` | І |
| 3 | `msl_eastern_watch` (чинна, тепер вимагає ряд 2) | повна армія, половина ресурсів **і фортеця (`fort_15th` і вище) в `4246` у власності**; підсвічувати `4246` | без змін | І |
| 4 | `msl_town_charter` (нова) | `adm_tech = 12`, суд чи ратуша в `4246` | на `4246`: `blr_mstislavl_free_service` або `blr_mstislavl_bound_land` | Д + АІ |
| 5 | `msl_guard_dnieper_gate` (чинна, тепер вимагає ряд 4) | `293` або розвиток 65 і традиція 25 | без змін (4 претензії `smolensk_area`) | І |

Варіанти: **a** — «земля йде з князем»: `rip_msl_land_goes`, +25 дипломатичної сили,
шляхті +10, −5 легітимності. **b** — «земля лишається»: `rip_msl_land_stays`,
+5 легітимності, шляхті −10.

### 5.4. Спільні колонки малих держав

Колонки 2 і 3 `Belarus_Missions.txt` лишаються без нових місій: це об'єднавча рамка,
а не суперечка тега.

| Ряд | Колонка 1: `VTB` | Колонка 1: `MSK` | Колонка 1: `MSL` | Колонка 2 (спільна) | Колонка 3 (спільна) |
|---|---|---|---|---|---|
| 1 | `vtb_dvina_tolls` | `msk_nemiga_burghers` | `msl_sozh_bulwark` | `blr_minor_free_banner` | `blr_minor_diplomatic_terms` |
| 2 | **`vtb_voivode_by_will`** | `msk_svislach_workshops` | **`msl_prince_and_patrimony`** | `blr_minor_white_ruthenia` | `blr_minor_town_laws` |
| 3 | `vtb_guild_charters` | **`msk_voit_charter`** | `msl_eastern_watch` | `blr_minor_pripyat_minsk` | `blr_minor_ruthenian_press` |
| 4 | **`vtb_town_court`** | `msk_crossroads_capital` | **`msl_town_charter`** | `blr_minor_proclaim_belarus` | |
| 5 | `vtb_baltic_outlet` | **`msk_tribunal_sessions`** | `msl_guard_dnieper_gate` | | |

Кожен тег бачить 5 + 4 + 3 = 12 місій. Стрілки в колонках — на один ряд; єдина
міжколонкова (`blr_minor_ruthenian_press` → `blr_minor_proclaim_belarus`) уже
відповідає правилу. Колонка 4 лишається загальній адміністративній серії.

У колонці 2 змінюються претензії (рішення автора 28.11.2026): не більше чотирьох
провінцій на нагороду, і кожна з семи провінцій капстоуна
`blr_minor_proclaim_belarus` лишається з претензією.

| Місія | Умова | Нагорода |
|---|---|---|
| `blr_minor_free_banner` | без змін | тимчасові претензії лише на `white_ruthenia_area` (`292`, `771`, `4246`) |
| `blr_minor_white_ruthenia` | без змін | `belarusian_white_ruthenian_levy`; претензії на `276`, `4115`, `278`, `1941` замість `pripyat_area` й `275` |
| `blr_minor_pripyat_minsk` | `276`, `4115`, `278`, `1941` у себе чи в підданого (замість обох областей); підсвічування — ці чотири провінції | `turov_pripyat_wardens`; претензія на `275` |

Усі претензії — `add_claim = ROOT` із захистом `is_core`, `is_claim` і власності.
Місія `blr_minor_pripyat_minsk` стає легшою (4 провінції замість 8), а претензій на
`4242`, `4544`, `4537` і `4545` це дерево більше не дає.

У колонці 3 змінюється один шлях `blr_minor_diplomatic_terms`: замість
`num_of_allies = 2` — `any_ally = { is_rival = LIT }`, тобто союзник, який є
суперником Литви. Решта шляхів без змін: `alliance_with = LIT`, `is_subject_of = LIT`,
`owns = 272`, `NOT = { exists = LIT }`. Нагорода та сама.

### 5.5. `BLR`: якою мовою пише земський писар

**Суперечка.** Статут 1566 року, розділ 4, артикул 1: земський писар пише всі листи й
позви «по Руску литерами и словы Рускими», а не іншою мовою
([текст](https://ru.wikisource.org/wiki/%D0%A1%D1%82%D0%B0%D1%82%D1%83%D1%82_%D0%92%D0%B5%D0%BB%D0%B8%D0%BA%D0%BE%D0%B3%D0%BE_%D0%BA%D0%BD%D1%8F%D0%B6%D0%B5%D1%81%D1%82%D0%B2%D0%B0_%D0%9B%D0%B8%D1%82%D0%BE%D0%B2%D1%81%D0%BA%D0%BE%D0%B3%D0%BE_1566_%D0%B3%D0%BE%D0%B4%D0%B0/1855_(%D0%94%D0%9E)/%D0%A0%D0%B0%D0%B7%D0%B4%D0%B5%D0%BB_4),
**Д**, звірено дослівно). 1697 року польська замінила руську в канцелярії та судах, хоч
це й суперечило Статуту 1588 року
([Statutes of Lithuania](https://en.wikipedia.org/wiki/Statutes_of_Lithuania), **Д**).
Кампанія, де `BLR` лишає руську мову або свідомо додає польську й латину, — **АІ**.

| Ряд | Колонка 1 | Колонка 2 | Колонка 3 | Колонка 4 |
|---|---|---|---|---|
| 1 | `blr_podlasie_west` | `blr_minsk_seat` | `blr_smolensk_claims` | `blr_statute_codex` (тепер ще й подія `rip_blr_rights.4`) |
| 2 | `blr_podlasie_secured` | `blr_dnieper_river_trade` | `blr_smolensk_fortress` | `blr_confessional_peace` |
| 3 | `blr_vilnius_march` | `blr_unified_diet` | `blr_eastern_rampart` | `blr_golden_statute` |
| 4 | | | | **`blr_chancery_word`** |

`blr_chancery_word` (нова, **Д + АІ**). Вимагає `blr_golden_statute`; умови —
епоха абсолютизму чи революцій, `stability = 2`, суди чи ратуші в 5 провінціях.
Нагорода — 10 престижу й на 9125 днів `blr_ruthenian_records` або
`blr_mixed_records` за прапорцем. Разом 13 місій.

Одна правка чинних зв'язків: у `blr_unified_diet` лишити
`required_missions = { blr_dnieper_river_trade }`, а другу вимогу перенести в умову
(`mission_completed = blr_confessional_peace`), щоб прибрати стрілку через колонку.

Варіанти `rip_blr_rights.4`: **a** — «лише руські слова»: `rip_blr_words_ruthenian`,
духовенству +10, шляхті −5. **b** — «прийняти польську й латину»:
`rip_blr_words_mixed`, +25 дипломатичної сили, шляхті +5, духовенству −10.

### 5.6. Поліське дерево: `RPS` і `TRV`

Нові серії (`generic = no`, `NOT = { map_setup = map_setup_random }`) займають колонки
1–4; колонки 2–4 спільні для обох тегів. Колонку 5 лишено `gen_europe`. Для сформованого `RPS` це заодно
закриває порожнечу над діаспорою (розділ 2.4). Колонка 1 у кожного тега своя.

| Ряд | Колонка 1: `TRV` | Колонка 1: `RPS` | Колонка 2 (Прип'ять) | Колонка 3 (сплав і торг) | Колонка 4 (слово й місто) |
|---|---|---|---|---|---|
| 1 | `trv_cyril_chair` | `rps_pinsk_quays` | `pls_pripyat_fords` | `pls_timber_floats` | `pls_parish_schools` |
| 2 | `trv_see_nomination` | `rps_volok_survey` | `pls_marsh_wardens` | `pls_river_markets` | `pls_town_charter` |
| 3 | `trv_see_settlement` | `rps_forest_statute` | `pls_pripyat_basin` | `pls_dnieper_road` | |

Тег бачить 3 + 3 + 3 + 2 = 11 місій. Стрілки лише в колонках, між колонками їх немає.

Карта (звірено з `provinces.bmp` і `rivers.bmp`): Прип'ять у грі тече `278` → `1941`
→ `4115` і впадає в Дніпро біля `280`. `278`, `1941` і `4545` — болота за картою
рельєфу, а `4115` — ліси. `4115` лежить у `minsk_area` й не межує з `1941`, тож
умови спираються на володіння, а не на суцільний кордон.

#### `TRV`: хто дає катедру

**Суперечка.** Туровська єпархія — від кінця XI століття; кафедра згодом перейшла в
околиці Пінська (дату переходу дослідники ставлять по-різному), після 1519 року Пінськ
дістала королева Бона, а 1596-го єпископ Іона Гоголь підписав унію
([єпархія Турова й Пінська](https://en.wikipedia.org/wiki/Belarusian_Orthodox_Eparchy_of_Turov_and_Pinsk),
**Д**). Перше правило Віленського собору 1509 року відлучало того, хто здобув катедру
за життя єпископа, без згоди митрополита й єпископів або без обрання князями й панами;
інші правила обмежували панів із «правом подавання»
([Вікіпедія](https://uk.wikipedia.org/wiki/%D0%92%D1%96%D0%BB%D0%B5%D0%BD%D1%81%D1%8C%D0%BA%D0%B8%D0%B9_%D1%86%D0%B5%D1%80%D0%BA%D0%BE%D0%B2%D0%BD%D0%B8%D0%B9_%D0%A1%D0%BE%D0%B1%D0%BE%D1%80_1509-1510_%D1%80%D1%80.),
[ВУЕ](https://vue.gov.ua/%D0%92%D1%96%D0%BB%D0%B5%D0%BD%D1%81%D1%8C%D0%BA%D0%B8%D0%B9_%D0%A1%D0%BE%D0%B1%D0%BE%D1%80_1509),
**Д**; дати собору в джерелах розходяться). У XVI столітті на катедру дивилися з
кількох боків: Бона зі свого подавання віддала пінсько-туровське владицтво
лещинському архімандритові Макарію; Острозькі дістали Туров із правом подавання
церков; 1549 року Сигізмунд II Август писав, що подавання туровської катедри здавна
господарське
([Чистович](https://azbyka.ru/otechnik/Ilarion_Chistovich/ocherk-istorii-zapadno-russkoj-tserkvi/2),
[Бондаренко](https://www.academia.edu/126416760/%D0%91%D0%BE%D0%BD%D0%B4%D0%B0%D1%80%D0%B5%D0%BD%D0%BA%D0%BE_%D0%90_%D0%90_%D0%91%D0%BE%D1%80%D1%8C%D0%B1%D0%B0_%D0%BA%D0%BD%D1%8F%D0%B7%D0%B5%D0%B9_%D0%9E%D1%81%D1%82%D1%80%D0%BE%D0%B6%D1%81%D0%BA%D0%B8%D1%85_%D0%B8_%D0%AF%D1%80%D0%BE%D1%81%D0%BB%D0%B0%D0%B2%D0%B8%D1%87%D0%B5%D0%B9_%D0%B7%D0%B0_%D0%B8%D0%BD%D0%B2%D0%B5%D1%81%D1%82%D0%B8%D1%82%D1%83%D1%80%D1%83_%D0%B2_%D0%A2%D1%83%D1%80%D0%BE%D0%B2%D1%81%D0%BA%D0%BE%D0%B9_%D0%B8_%D0%9F%D0%B8%D0%BD%D1%81%D0%BA%D0%BE%D0%B9_%D0%B5%D0%BF%D0%B0%D1%80%D1%85%D0%B8%D0%B8_%D0%92%D0%B5%D1%81%D1%82%D0%BD%D0%B8%D0%BA_%D0%95%D0%BA%D0%B0%D1%82%D0%B5%D1%80%D0%B8%D0%BD%D0%B1%D1%83%D1%80%D0%B3%D1%81%D0%BA%D0%BE%D0%B9_%D0%B4%D1%83%D1%85%D0%BE%D0%B2%D0%BD%D0%BE%D0%B9_%D1%81%D0%B5%D0%BC%D0%B8%D0%BD%D0%B0%D1%80%D0%B8%D0%B8_2024_48_%D0%A1_127_160);
обидві сторінки не відкрилися,
пошукові перекази, **Д** з цією обмовкою). Вибір у події — **І**: правило собору
передбачало обрання панами, а двір називав катедру своєю. Кирило Туровський (XII ст.)
— відома постать єпархії.

| Ряд | Ключ | Умова | Нагорода |
|---|---|---|---|
| 1 | `trv_cyril_chair` | `1941` у власності, храм чи собор у ньому | 10 престижу; на `1941` `trv_cyril_precinct` |
| 2 | `trv_see_nomination` | `religion_group = christian`, `stability = 1`, `religious_unity = 0.9` | подія `rip_pls_rights.1` |
| 3 | `trv_see_settlement` | `278` у себе чи в підданого або розвиток `1941` 8 | `trv_elected_see` або `trv_named_see` за прапорцем |

Варіанти `rip_pls_rights.1`: **a** — «обирає собор»: `rip_trv_see_elected`,
духовенству +10, шляхті −5. **b** — «називає князь»: `rip_trv_see_named`,
+5 легітимності, духовенству −10, шляхті +5.

#### `RPS`: кому лишаються борті й озера

**Суперечка.** 1552–1555 років за наказом королеви Бони Пінське й Клецьке князівства
описали й обміряли на волоки; [писцеву книгу](https://www.prlib.ru/en/node/436938)
склав пінський староста Станіслав Хвальчевський (див. також
[огляд](https://booksite.ru/fulltext/1/001/007/079/79443.htm); пошуковий переказ, **Д**).
Розділ 10 Статуту 1588 року
([текст](https://be.wikisource.org/wiki/%D0%A1%D1%82%D0%B0%D1%82%D1%83%D1%82_%D0%92%D0%9A%D0%9B_%E2%80%94_%D0%A0%D0%B0%D0%B7%D1%8C%D0%B4%D0%B7%D0%B5%D0%BB_10._%D0%9E_%D0%BF%D1%83%D1%89%D1%83,_%D0%BE_%D0%BB%D0%BE%D0%B2%D1%8B,_%D0%BE_%D0%B4%D0%B5%D1%80%D0%B5%D0%B2%D0%BE_%D0%B1%D0%BE%D1%80%D1%82%D0%BD%D0%BE%D0%B5,_%D0%BE_%D0%BE%D0%B7%D0%B5%D1%80%D0%B0_%D0%B8_%D1%81%D0%B5%D0%BD%D0%BE%D0%B6%D0%B0%D1%82%D0%B8))
зберігав за звичаєм «входи» власників бортних дерев, озер і сіножатей у чужій пущі, і
власник пущі не міг їх відібрати (артикул 3); суперечки про борті вирішували за
знаками (6), за шкоду озерам і язам платили 12 рублів (7), біля бобрового зерем'я
заборонялося орати й косити (9) (**Д**, переказ тексту Вікіджерел). Королівські пущі
1559 року оглянув Григорій Волович: видання 1867 року містить грамоти й привілеї на
входи в пущі та землі, а також пінські привілеї 1554 року
([бібліотечний опис](https://www.pbc.biaman.pl/dlibra/publication/714/edition/1286);
самого тексту не читано). Конфлікт цих входів із волочною помірою — **І**; конкретних
пінських справ не звірено. Пінськ отримав Магдебурзьке право 1581 року.

| Ряд | Ключ | Умова | Нагорода |
|---|---|---|---|
| 1 | `rps_pinsk_quays` | `278` у власності, торгова будівля | 25 дипломатичної сили; на `278` `rps_pinsk_staple` |
| 2 | `rps_volok_survey` | `adm_tech = 12`, суд чи ратуша в `278` | подія `rip_pls_rights.2` |
| 3 | `rps_forest_statute` | суди чи ратуші у 2 провінціях, `stability = 1` | `rps_volok_rolls` або `rps_forest_custom` за прапорцем |

Варіанти `rip_pls_rights.2`: **a** — «обміряти й записати»: `rip_rps_survey`,
пів року доходу, шляхті +5, −25 адміністративної сили. **b** — «лишити звичай»:
`rip_rps_custom`, 5 престижу, шляхті −5.

#### Спільні місії

| Ключ | Умова | Нагорода |
|---|---|---|
| `pls_pripyat_fords` | фортеця (`fort_15th` і вище) в `278` або `1941` у власності | 5 армійської традиції; `pls_pripyat_ford` на провінції з фортецею |
| `pls_marsh_wardens` | повна армія, половина людських ресурсів | `pls_marsh_watch` на 7300 днів |
| `pls_pripyat_basin` | уся `pripyat_area` (`278`, `1941`, `4537`, `4545`) у себе чи в підданих | 10 престижу; тимчасові претензії на `minsk_area` (`276`, `4115`, `4242`, `4544`) |
| `pls_timber_floats` | майстерні в 2 провінціях | `pls_timber_rafts` на 7300 днів |
| `pls_river_markets` | торгові будівлі в 3 провінціях | 2 меркантилізму; `pls_river_staple` на 7300 днів |
| `pls_dnieper_road` | `4115` у себе чи в підданого, а `280` теж або союз із його власником | пів року доходу; `pls_dnieper_convoys` на 7300 днів |
| `pls_parish_schools` | храми чи собори в 2 провінціях | `pls_parish_letters` на 7300 днів |
| `pls_town_charter` | столиця з розвитком 12 і судом чи ратушею, `adm_tech = 12` | 25 адміністративної сили; на столиці `pls_town_court` |

Спільні місії — **АІ** на тлі географії; морських місій для `TRV` немає: Прип'яттю
флот EU4 не ходить. Перехід `TRV` → `RPS` (рішення це дозволяє) змінить колонку 1;
чи зберігається виконаний стан спільних ключів `pls_*`, треба перевірити в грі.

## 6. Нові модифікатори

Файл `common/event_modifiers/RIP_BELARUS_modifiers.txt` (паралельна сесія вже додала
туди `polotsk_magistracy_collegium`, тож спершу злиття). «П» — провінційний, «К» —
країнний; не змішувати API.

| Модифікатор | Тип | Ефекти | Тривалість |
|---|---|---|---|
| `blr_vitebsk_land_court` | П | `local_tax_modifier = 0.1`, `local_unrest = -1` | постійно |
| `blr_vitebsk_castle_court` | П | `local_defensiveness = 0.2`, `local_tax_modifier = 0.05` | постійно |
| `blr_minsk_prince_bench` | К | `global_autonomy = -0.05`, `stability_cost_modifier = -0.05` | постійно |
| `blr_minsk_elected_bench` | К | `global_unrest = -1`, `burghers_loyalty_modifier = 0.05` | постійно |
| `blr_mstislavl_free_service` | П | `local_manpower_modifier = 0.15`, `local_unrest = -1` | постійно |
| `blr_mstislavl_bound_land` | П | `local_tax_modifier = 0.1`, `local_defensiveness = 0.15` | постійно |
| `blr_ruthenian_records` | К | `stability_cost_modifier = -0.1`, `global_unrest = -1` | 9125 |
| `blr_mixed_records` | К | `diplomatic_reputation = 1`, `idea_cost = -0.05` | 9125 |
| `trv_cyril_precinct` | П | `local_tax_modifier = 0.1`, `local_unrest = -1` | постійно |
| `trv_elected_see` | К | `tolerance_own = 1`, `church_loyalty_modifier = 0.05` | постійно |
| `trv_named_see` | К | `stability_cost_modifier = -0.1`, `nobles_loyalty_modifier = 0.05` | постійно |
| `rps_pinsk_staple` | П | `province_trade_power_modifier = 0.2`, `local_production_efficiency = 0.1` | постійно |
| `rps_volok_rolls` | К | `global_tax_modifier = 0.05`, `global_autonomy = -0.05` | постійно |
| `rps_forest_custom` | К | `global_unrest = -1`, `manpower_recovery_speed = 0.1` | постійно |
| `pls_pripyat_ford` | П | `local_defensiveness = 0.15`, `local_hostile_attrition = 1` | постійно |
| `pls_marsh_watch` | К | `manpower_recovery_speed = 0.1`, `fort_maintenance_modifier = -0.1` | 7300 |
| `pls_timber_rafts` | К | `production_efficiency = 0.05`, `global_trade_goods_size_modifier = 0.05` | 7300 |
| `pls_river_staple` | К | `trade_efficiency = 0.1`, `trade_steering = 0.1` | 7300 |
| `pls_dnieper_convoys` | К | `global_trade_power = 0.1`, `global_tax_modifier = 0.05` | 7300 |
| `pls_parish_letters` | К | `global_institution_spread = 0.15`, `stability_cost_modifier = -0.05` | 7300 |
| `pls_town_court` | П | `local_tax_modifier = 0.1`, `local_development_cost = -0.05` | постійно |

Зміна лояльності станів — через наявний `rip_estate_mood_effect` (діє лише за
наявного стану). Легітимність — `add_legitimacy_equivalent`.

## 7. Нові ключі локалізації

Новий англійський файл `localisation/RIP_shared_belarus_rights_l_english.yml`
(чинний `affairs`-файл зараз редагує паралельна сесія). Дослівні англійські копії —
у наявні `localisation/replace/RIP_shared_belarus_content_l_<мова>.yml`; потім
оновити `catalogue_key_digests` у `docs/data/localisation_replace_manifest.json`.
Тексти нижче — чернетки для редактора.

```yaml
l_english:
 # missions
 vtb_voivode_by_will_title:0 "A Voivode of Our Will"
 vtb_voivode_by_will_desc:0 "The boyars and townsmen of Vitebsk ask for a voivode the land can accept, one who swears to punish no man without a lawful hearing. Whoever sits in the castle, the land will remember how he came there."
 vtb_town_court_title:0 "The Town Court"
 vtb_town_court_desc:0 "A court under Magdeburg law would answer to the townsmen. The castle already asks where its own writ would stop."
 msk_voit_charter_title:0 "The Voit of Minsk"
 msk_voit_charter_desc:0 "A town under Magdeburg law needs a voit to judge its burghers. The burghers have a man in mind, and so does the court."
 msk_tribunal_sessions_title:0 "The High Court at Minsk"
 msk_tribunal_sessions_desc:0 "A high court sitting in Minsk would bring litigants and clerks from every county. Navahrudak will ask why its own turn should grow shorter."
 msl_prince_and_patrimony_title:0 "Prince and Patrimony"
 msl_prince_and_patrimony_desc:0 "A serving prince may change his sovereign. Whether the castle at Mstislavl goes with him is another matter."
 msl_town_charter_title:0 "A Charter for Mstislavl"
 msl_town_charter_desc:0 "A charter would give the townsmen their own court and market days below the castle. It would also say whose town this is."
 blr_chancery_word_title:0 "The Words of the Rolls"
 blr_chancery_word_desc:0 "The land scribe writes every letter and summons, and his language decides who can read the court rolls. The diet will argue the matter long after the seal is pressed."
 trv_cyril_chair_title:0 "The Chair of Cyril"
 trv_cyril_chair_desc:0 "Bishop Cyril preached and wrote at Turov long before our fathers. A church over his chair will remind the metropolitan whose see it is."
 trv_see_nomination_title:0 "Who Gives the See"
 trv_see_nomination_desc:0 "When the bishop of Turov and Pinsk dies, the clergy, the boyars and the court each claim a say in his successor."
 trv_see_settlement_title:0 "The Bishop's Seat"
 trv_see_settlement_desc:0 "Between Turov and Pinsk the bishop needs a house, a chapter and an income. Where he lives, the see will be said to live."
 rps_pinsk_quays_title:0 "The Quays of Pinsk"
 rps_pinsk_quays_desc:0 "Timber, wax and salt change boats at Pinsk. Whoever keeps the quays keeps the toll."
 rps_volok_survey_title:0 "The Volok Survey"
 rps_volok_survey_desc:0 "Surveyors want to lay the marsh country out in voloks and write every holding into the rolls. The bee trees and fishing weirs stand on no roll yet."
 rps_forest_statute_title:0 "Forests and Lakes"
 rps_forest_statute_desc:0 "A law of forests, hunting, bee trees, lakes and hay meadows would say who may take what from the marsh. The courts will have to enforce it."
 pls_pripyat_fords_title:0 "Fords of the Pripyat"
 pls_pripyat_fords_desc:0 "Few roads cross the marsh, and each ford is a gate. A fort beside one of them can close the country."
 pls_marsh_wardens_title:0 "Marsh Wardens"
 pls_marsh_wardens_desc:0 "Men who know the paths through the bog can watch what no garrison sees."
 pls_pripyat_basin_title:0 "One Marsh Country"
 pls_pripyat_basin_desc:0 "From Pinsk to Turov and Slutsk the marsh is one country. Beyond it lie Minsk and the upper rivers."
 pls_timber_floats_title:0 "Timber on the Flood"
 pls_timber_floats_desc:0 "Rafts of oak and pine go down on the spring flood. They need sawyers, rope and a landing where they are counted."
 pls_river_markets_title:0 "River Markets"
 pls_river_markets_desc:0 "Salt comes up the river and wax goes down it. A market at each landing keeps the trade within our walls."
 pls_dnieper_road_title:0 "Down to the Dnieper"
 pls_dnieper_road_desc:0 "Below Mazyr the Pripyat joins the Dnieper. Our rafts need a friend, or a master, at the mouth."
 pls_parish_schools_title:0 "Parish Letters"
 pls_parish_schools_desc:0 "Deacons teach reading at the church door. A few more such doors would fill our chancery."
 pls_town_charter_title:0 "A Town of Its Own Court"
 pls_town_charter_desc:0 "A town with its own court and scales keeps its quarrels at home. The starosta will ask for his share of the fines."

 # tooltips
 msk_tribunal_sessions_tt:0 "Hold [4537.GetName], or raise [276.GetName] to development 20."
 pls_pripyat_basin_tt:0 "We or our subjects hold every province of the Pripyat area."
 pls_dnieper_road_tt:0 "Hold [4115.GetName], and either hold [280.GetName] or be allied with its owner."
 vtb_town_court_reward_tt:0 "The court follows the answer given about the voivode."
 msk_tribunal_sessions_reward_tt:0 "The bench follows the answer given about the voit."
 msl_town_charter_reward_tt:0 "The charter follows the answer given about the patrimony."
 blr_chancery_word_reward_tt:0 "The rolls follow the answer given to the land scribe."
 trv_see_settlement_reward_tt:0 "The see follows the answer given when it stood vacant."
 rps_forest_statute_reward_tt:0 "The law follows the answer given to the surveyors."

 # events
 rip_blr_rights.1.t:0 "Who Gives the Voivode"
 rip_blr_rights.1.d:0 "The boyars and townsmen lay an old custom before the court: the voivode is given to the land by its will, and when the land complains of him another is sent. Our chancellor asks whether the custom binds us too."
 rip_blr_rights.1.a:0 "By the land's will"
 rip_blr_rights.1.b:0 "By the prince's seal"
 rip_blr_rights.2.t:0 "Who Seats the Voit"
 rip_blr_rights.2.d:0 "The voit holds court over the townsmen and keeps a share of the fines. Whoever names him names the judge of Minsk."
 rip_blr_rights.2.a:0 "The prince names him"
 rip_blr_rights.2.b:0 "Let the burghers propose"
 rip_blr_rights.3.t:0 "Does the Land Follow"
 rip_blr_rights.3.d:0 "A prince of our house asks that his patrimony be written into his oath, so that it travels with him to any lord he serves. The clerks of Moscow and of Vilnius would each read such an oath their own way."
 rip_blr_rights.3.a:0 "The land goes too"
 rip_blr_rights.3.b:0 "The land stays here"
 rip_blr_rights.4.t:0 "Words of the Court Rolls"
 rip_blr_rights.4.d:0 "The draft statute bids the land scribe write every letter and summons in Ruthenian letters and words, and in no other speech. Families who send their sons to Polish and Latin schools ask for room in the rolls."
 rip_blr_rights.4.a:0 "Ruthenian words alone"
 rip_blr_rights.4.b:0 "Admit Polish and Latin"
 rip_pls_rights.1.t:0 "A Vacant See"
 rip_pls_rights.1.d:0 "The bishop is dead. The clergy and the lords ask to choose his successor in council, while our chancery holds that the see lies in the prince's gift."
 rip_pls_rights.1.a:0 "Let the council choose"
 rip_pls_rights.1.b:0 "The prince will name"
 rip_pls_rights.2.t:0 "Paths Through the Forest"
 rip_pls_rights.2.d:0 "Village elders say their kin have always kept bee trees and beaver lodges on land held by others. The surveyors ask whether such paths belong in the rolls."
 rip_pls_rights.2.a:0 "Measure and record them"
 rip_pls_rights.2.b:0 "Keep the old custom"

 # modifiers
 blr_vitebsk_land_court:0 "Vitebsk Land Court"
 desc_blr_vitebsk_land_court:0 "The court sits by the custom of the land."
 blr_vitebsk_castle_court:0 "Castle Court of Vitebsk"
 desc_blr_vitebsk_castle_court:0 "The castle holds court under the prince's seal."
 blr_minsk_prince_bench:0 "The Prince's Bench"
 desc_blr_minsk_prince_bench:0 "Judges named by the court sit at Minsk."
 blr_minsk_elected_bench:0 "Elected Bench of Minsk"
 desc_blr_minsk_elected_bench:0 "Judges chosen at the county assemblies sit at Minsk."
 blr_mstislavl_free_service:0 "Free Service of Mstislavl"
 desc_blr_mstislavl_free_service:0 "The boyars keep their patrimonies whichever lord the prince serves."
 blr_mstislavl_bound_land:0 "Bound Land of Mstislavl"
 desc_blr_mstislavl_bound_land:0 "The patrimony stays with the land and its court."
 blr_ruthenian_records:0 "Ruthenian Court Rolls"
 desc_blr_ruthenian_records:0 "The land scribes write in Ruthenian letters and words."
 blr_mixed_records:0 "Rolls in Three Tongues"
 desc_blr_mixed_records:0 "Polish and Latin stand beside Ruthenian in the court rolls."
 trv_cyril_precinct:0 "Cyril's Precinct"
 desc_trv_cyril_precinct:0 "The cathedral precinct draws readers and pilgrims."
 trv_elected_see:0 "A See Chosen in Council"
 desc_trv_elected_see:0 "Clergy and laity choose the bishop together."
 trv_named_see:0 "A See in the Prince's Gift"
 desc_trv_named_see:0 "The prince names the bishop, and the boyars expect to be heard."
 rps_pinsk_staple:0 "Pinsk Staple"
 desc_rps_pinsk_staple:0 "Boats unload and pay at the Pinsk quays."
 rps_volok_rolls:0 "Volok Rolls"
 desc_rps_volok_rolls:0 "Holdings and forest paths are written into the rolls."
 rps_forest_custom:0 "Forest Custom"
 desc_rps_forest_custom:0 "Bee trees, weirs and beaver lodges are held by old usage."
 pls_pripyat_ford:0 "Fortified Ford"
 desc_pls_pripyat_ford:0 "A fort commands the crossing."
 pls_marsh_watch:0 "Marsh Watch"
 desc_pls_marsh_watch:0 "Wardens keep the paths through the bog."
 pls_timber_rafts:0 "Timber Rafts"
 desc_pls_timber_rafts:0 "Rafts carry timber down on the spring flood."
 pls_river_staple:0 "River Markets"
 desc_pls_river_staple:0 "The landing places keep the river trade."
 pls_dnieper_convoys:0 "Dnieper Convoys"
 desc_pls_dnieper_convoys:0 "Our rafts and barges travel on to the Dnieper."
 pls_parish_letters:0 "Parish Letters"
 desc_pls_parish_letters:0 "Deacons teach reading at the church door."
 pls_town_court:0 "Town Court"
 desc_pls_town_court:0 "The town judges its own disputes."
```

Прапорці локалізації не потребують: `rip_vtb_voivode_by_will`,
`rip_vtb_voivode_of_prince`, `rip_msk_voit_of_prince`, `rip_msk_voit_of_burghers`,
`rip_msl_land_goes`, `rip_msl_land_stays`, `rip_blr_words_ruthenian`,
`rip_blr_words_mixed`, `rip_trv_see_elected`, `rip_trv_see_named`, `rip_rps_survey`,
`rip_rps_custom`. Серії `trv_missions_1`, `rps_missions_1`, `pls_missions_2`,
`pls_missions_3`, `pls_missions_4` локалізації теж не мають.

## 8. Порядок реалізації

1. Дочекатися злиття паралельної роботи над білоруськими подіями й текстами та гілки
   з розділом 3b глосарія.
2. `missions/Polesia_Missions.txt` і правки `Belarus_Missions.txt` (серія на колонку,
   ряди з розділу 5).
3. `events/RIP_shared_belarus_Rights.txt` з просторами `rip_blr_rights` і
   `rip_pls_rights`; кожна відповідь має `ai_chance` з `factor = 50`.
4. Модифікатори, локалізація чотирма мовами, хеші маніфесту.
5. Нова перевірка `tests/check_belarus_polesia_missions.py` за зразком
   `check_plt_missions.py`: розкладка, претензії (≤4, із захистом), кожна подія
   запускається, кожен прапорець і ставиться, і читається, ключі в чотирьох мовах.
6. `TRV` в таблиці осідків (розділ 10, пункт 6) і звуження `polesian_belarus.3.a`
   (пункт 9), якщо його не зробила робота над подіями.
7. `docs/HANDOFF.md`, потім перевірка в EU4: появи `VTB`, `MSK`, `MSL`, `TRV` (разом
   із новим рішенням про осідок), формування `RPS` і `BLR`, стрілки, колонки 2–4 у
   `RPS`. Ваги ШІ перевіряти на державах, що існують зі старту: за виміром 28.11
   щойно створена скриптом країна бере перший варіант попри `ai_chance`.

## 9. Перевірені ідентифікатори

Власник і ядра — стан на 1444.11.11 (історія мода поверх ванільної), область — із
ванільної `map/area.txt`.

| ID | Назва | Область | Власник | Ядра |
|---|---|---|---|---|
| `38` | Riga | `livonia_area` | `RIG` | `RIG` |
| `272` | Vilna | `lithuania_area` | `LIT` | `LIT` |
| `275` | Polotsk | `pskov_area` | `PLT` | `PLT`, `LIT` |
| `276` | Minsk | `minsk_area` | `LIT` | `LIT`, `MSK` |
| `278` | Pinsk | `pripyat_area` | `LIT` | `LIT` |
| `280` | Kyiv | `west_dniepr_area` | `KIE` | `KIE` |
| `292` | Mogilev | `white_ruthenia_area` | `LIT` | `LIT`, `PLT` |
| `293` | Smolensk | `smolensk_area` | `LIT` | `SMO`, `LIT` |
| `771` | Vitebsk | `white_ruthenia_area` | `LIT` | `LIT`, `PLT`, `VTB` |
| `1941` | Turov | `pripyat_area` | `KIE` | `KIE`, `TRV` |
| `4115` | Mazyr | `minsk_area` | `LIT` | `LIT`, `TRV` |
| `4242` | Ula | `minsk_area` | `LIT` | `PLT`, `LIT`, `VTB` |
| `4246` | Mstislav | `white_ruthenia_area` | `LIT` | `LIT`, `PLT`, `MSL` |
| `4537` | Nowogrodek | `pripyat_area` | `LIT` | `LIT` |
| `4544` | Bobrujsk | `minsk_area` | `LIT` | `LIT` |
| `4545` | Sluck | `pripyat_area` | `LIT` | `LIT`, `MSK` |

Помилкові в подіях: `1934` (Lucania) і `2400` (Hsipaw) — `map/definition.csv`.
Теги `RPS`, `MSK`, `TRV`, `VTB`, `MSL`, `BLR`, `PLT`, `KIE`, `LIT`, `SMO`, `RIG`,
`CHR`, `UZH`, `PDL`, `HLC` визначені в `common/country_tags` мода чи ванілі.

## 10. Рішення автора

1. **Вирішено автором 28.11.2026:** для `VTB`, `MSK` і `MSL` прийнято схему «колонка
   тега + спільні колонки» (розділ 5.4), а не окреме дерево на кожен тег. Це відповідає
   на відкрите питання 5 [геймдизайн-аналізу](GAMEDESIGN_ANALYSIS_20261125.uk.md) щодо
   цих трьох тегів; дозволу на зміну скрипту це рішення ще не дає.
2. **Вирішено автором 28.11.2026:** у `MSL` лишається суперечка «чи їде вотчина за
   князем» як позначене тлумачення (**І**); на міський суд її не замінюємо. Юридичної
   норми так і не знайдено: якщо вона знайдеться, позначку опори треба оновити.
3. **Вирішено автором 28.11.2026:** `blr_chancery_word` лишається доступною тільки з
   епохи абсолютизму, а чотири наявні постійні модифікатори `BLR` лишаються поруч із
   новим 25-річним. Для порівняння: у деревах місій `CHR` чотири різні постійні
   модифікатори країни (на одному шляху три), `PDL` — шість, `UZH` — десять з
   урахуванням гілок.
4. **Вирішено автором 28.11.2026:** претензії `blr_minor_free_banner` (було 7
   провінцій) і `blr_minor_white_ruthenia` (було 5) звужуються до чотирьох або менше,
   а `blr_minor_pripyat_minsk` вимагає чотири провінції замість двох областей. Розклад
   — у розділі 5.4.
5. **Вирішено автором 28.11.2026:** ШІ обирає відповіді в усіх шести нових подіях
   порівну (`ai_chance` з `factor = 50` на кожній).
6. **Вирішено автором 28.11.2026:** `TRV` додати до таблиці осідків під час
   реалізації (осідок `1941`). Потрібно: рядок у
   `common/scripted_triggers/rip_capital_loss_triggers.txt` і виправлений коментар про
   Траванкор; рішення `rip_seat_become_trv` в `decisions/RIP_CapitalLoss.txt` за
   зразком інших; ключі `rip_seat_become_trv_title` і `rip_seat_become_trv_desc`
   чотирма мовами; у `tests/check_ruthenian_capital_loss.py` — 13 рядків замість 12 і
   без заборони на `TRV`; оновлення
   [пояснення осідків](RUTHENIAN_NAMESAKE_SEAT.uk.md). `tests/check_turov_name.py`
   лишається: він стежить, щоб у ванілі не з'явився власний тег `TRV`. Архіви DLC і
   старі збереження не перевірялися.
7. **Вирішено автором 28.11.2026:** `msl_eastern_watch` вимагає ще й форт у `4246`
   (розділ 5.3), а в `blr_minor_diplomatic_terms` шлях «два будь-які союзи» замінює
   союзник, який є суперником Литви (розділ 5.4). Шлях не прибирається без заміни: за
   цією місією стоять уся колонка 3 і капстоун.
8. **Вирішено автором 28.11.2026:** білоруська культура в межах цього проєкту й далі
   не бачить русинських реформ і діаспори; тригери не змінюються.
9. **Вирішено автором 28.11.2026:** `polesian_belarus.3.a` замість постійних претензій
   на всі білоруські провінції (на старті їх 15) дає тимчасові й лише на ті, що
   межують із власними. Подію цей проєкт не змінює; пропонований ефект замість
   `add_permanent_claim`:

   ```
   every_province = {
   	limit = {
   		OR = {
   			culture = byelorussian
   			culture = byelorussian_new
   			culture = byelorussian_west_ruthenian
   			culture = byelorussian_west_slavic
   		}
   		NOT = { owned_by = ROOT }
   		NOT = { is_core = ROOT }
   		NOT = { is_claim = ROOT }
   		any_neighbor_province = { owned_by = ROOT }
   	}
   	add_claim = ROOT
   }
   ```

   Окремої стелі на кількість провінцій тут немає: її обмежує сам кордон.
10. **Звірку 28.11 виконано частково.**
    - Звірено: розділ 10 Статуту 1588 за текстом Вікіджерел (артикули 3, 6, 7, 9) і
      правила Віленського собору 1509 за двома енциклопедичними статтями (дати в них
      розходяться).
    - Звірено частково: Вітебськ (анотацію статті про втрату права прочитано, дата
      декрету — з переказу); ревізія Воловича 1559 року (бібліотечний опис підтверджує
      назву й склад, тексту не читано).
    - Лише пошукові перекази, перевірити перед виходом ігрових текстів: Бона й лист
      1549 року про туровську катедру; мінський привілей 14 березня 1499 року та
      призначення війта; пінська писцева книга 1552–1555 років.
