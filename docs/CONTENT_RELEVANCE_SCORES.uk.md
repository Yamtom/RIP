# Оцінка вмісту за близькістю до Русі й козаків (1–12)

Шкала: 1 — суто русинське або козацьке, 12 — ванільна глобальна річ. Оцінено одиниці вмісту (файли або групи подій, рішень, модифікаторів); сирі таблиці — у теці нотаток сесії.

## Розподіл

| Бал | Значення | Одиниць |
|---|---|---|
| 1 | суто русинське/козацьке | 818 |
| 2 | русинське з ширшим тлом | 191 |
| 3 | спільне русько-сусіднє | 175 |
| 4 | сусідні театри (степ, Польща, Туреччина) | 129 |
| 5 | змішане | 56 |
| 6 | ванільна система з русинськими вставками | 53 |
| 7 | ванільна система, помітно перероблена | 39 |
| 8 | ванільний файл із малою правкою для русинів | 105 |
| 9 | інший театр, русинів не стосується | 19 |
| 10 | інший театр, нікому не потрібне | 3 |
| 11 | службове/мертве | 2 |
| 12 | ванільна глобальна річ | 28 |

## Бали 9–11: чужі театри, кандидати на винесення

| Бал | Шлях | Що | Чому |
|---|---|---|---|
| 11 | `common/government_reforms/RIP_shared_global_government_reforms.txt` | `*` | Копія ванільної основи республіки для старих збережень; жоден інший скрипт на неї не посилається. |
| 11 | `common/scripted_effects/zz_validator_flag_defs.txt` | `*` | Службові заглушки прапорців, щоб мовчав статичний аналізатор; майже всі ванільні, гравець їх не бачить. |
| 10 | `common/event_modifiers/RIP_TUR_imperial_campaigns_modifiers.txt` | `*` | Похід Селіма на Сирію і Єгипет та залога Босфору; Русі не стосується |
| 10 | `common/event_modifiers/RIP_shared_modifiers.txt` | `GEN_compass` | Генуезькі компаси; ніде не вживається і Русі не стосується |
| 10 | `events/RIP_TUR_ImperialCampaigns.txt` | `*` | Походи Порти на Сирію, Єгипет і укріплення Босфору: інший театр, зв'язку з Руссю немає. |
| 9 | `common/event_modifiers/RIP_imperial_reckoning_modifiers.txt` | `rip_tur_uprooted_quarters, great_flight, harsh_devshirme, de` | Внутрішні османські зловживання: девширме, сургун, джелялі в Анатолії |
| 9 | `common/event_modifiers/border_principalities_modifiers.txt` | `qasim_khanate_*, kazan_pretender_claims, muscovite_puppet_kh` | Касимовське ханство і казанські претенденти під Москвою |
| 9 | `common/on_actions/RIP_TUR_ai_stability_on_actions.txt` | `*` | Знижує занепад Туреччини під ШІ під час лих |
| 9 | `common/on_actions/RIP_TUR_early_frontiers_on_actions.txt` | `*` | Претензії Туреччини під ШІ на Алеппо та угорський Дунай |
| 9 | `common/scripted_effects/rip_church_nodes_generated.txt` | `*` | Місійні вузли московської церкви у 80 торгових вузлах світу, від Конго до Пекіна; Київ лише один. |
| 9 | `common/scripted_effects/rip_claim_effects.txt` | `rip_add_temporary_claim_to_root` | Тимчасові претензії Росії на Турфан, Тарим і Лахор; лише місії Росії. |
| 9 | `common/scripted_triggers/rip_church_nodes_generated.txt` | `*` | Умови місійних вузлів московської церкви у 80 торгових вузлах світу. |
| 9 | `common/triggered_modifiers/RIP_TUR_ai_stability.txt` | `*` | Допомога Туреччині під ШІ під час лих і оборони Царгорода |
| 9 | `decisions/RIP_TUR_ImperialAbuses.txt` | `rip_tur_devshirme_northern_levy` | Набір хлопчиків до яничарів з усіх християнських земель Порти. |
| 9 | `decisions/RIP_TUR_ImperialAbuses.txt` | `rip_tur_surgun_forced_resettlement` | Примусове переселення ремісників до Константинополя; внутрішня османська справа. |
| 9 | `decisions/RIP_TUR_ImperialAbuses.txt` | `rip_tur_celali_anatolian_reprisals` | Придушення повстань джелялі в Анатолії; Русі не стосується. |
| 9 | `events/RIP_QAS_QasimKhanate.txt` | `*` | Касимовське ханство як васал Московії та боротьба за Казань; до Русі не має стосунку. |
| 9 | `events/RIP_TUR_DanubeCampaigns.txt` | `rip_tur_danube.1` | Османський похід на Буду проти Угорщини, без руського змісту. |
| 9 | `events/RIP_TUR_ImperialAbuses.txt` | `rip_tur_reckoning.5-10` | Девширме, примусове переселення й повстання джелалі в Анатолії: внутрішні справи Порти. |
| 9 | `events/RIP_shared_church_ChurchNodes_generated.txt` | `*` | Меню осередків російської православної церкви у торгових вузлах світу, від Патагонії до Японії; русинам недоступне. |
| 9 | `events/RIP_shared_orthodox_RussianOrthodox.txt` | `russian_orthodox.7,10,12` | Московія навертає Казань, Царгород і Сибір; до Русі не стосується. |
| 9 | `events/RIP_shared_steppe_SteppeRaiding.txt` | `steppe_raid.8-9` | Ногайські втікачі в Криму й Порті та прихід калмиків на Волгу. |
| 9 | `events/RIP_shared_steppe_SteppeRaiding.txt` | `steppe_raid.14-15` | Кримські набіги на Черкесію; Русь тут не згадано. |
| 9 | `events/RIP_shared_volga_history.txt` | `*` | Астрахань і Велика Орда для Криму, Орди й Росії: Поволжя без зв'язку з Руссю. |

## Бал 12: ванільні глобальні файли, які мод лише торкається

| Шлях | Що змінено |
|---|---|
| `common/bookmarks/rise_of_the_ottomans.txt` | Ванільна закладка про османів; мод лише зняв позначку «за замовчуванням». |
| `common/colonial_regions/00_colonial_regions.txt` | Ванільний перелік колоніальних регіонів світу для всіх країн; умови й провінції не змінено. |
| `common/cultures/00_cultures.txt` | Ванільний список культур усього світу; мод змінює лише східнослов'янські, західнослов'янські й карпатські записи. |
| `common/estates/01_church.txt` | Ванільний стан духовенства для всіх країн; мод дописує до переліку власні привілеї та групу west_ruthenian. |
| `common/estates/02_nobility.txt` | Ванільний стан шляхти для всіх країн; мод додає кілька руських рядків. |
| `common/estates/03_burghers.txt` | Ванільний стан міщан для всіх країн; мод додає руські привілеї та власну назву стану. |
| `common/government_reforms/RIP_RUS_government_reforms.txt` | Вісім ванільних московських і православних реформ; мод лише допускає до них віру russian_orthodox. |
| `common/governments/00_governments.txt` | Ванільна сітка урядів і реформ усіх країн; мод вписує в неї власні реформи. |
| `common/great_projects/01_monuments.txt` | 138 ванільних чудес світу; мод змінює умови лише трьох. |
| `common/ideas/00_country_ideas.txt` | Ванільні національні ідеї сотень країн; мод лише виніс із файлу три набори. |
| `common/ideas/zz_group_ideas.txt` | Ванільні групові ідеї народів світу; мод лише виніс із файлу два набори. |
| `common/new_diplomatic_actions/00_diplomatic_actions.txt` | Копія ванільного файлу; єдина зміна - два виправлення змінної позик ШІ |
| `common/on_actions/00_on_actions.txt` | Копія ванільного файлу; змінено лише захисні перевірки існування власника |
| `common/religious_conversions/00_religious_conversions.txt` | Ванільні правила поширення вір і центрів Реформації для всього світу. |
| `common/scripted_effects/01_scripted_effects_for_on_actions.txt` | Повне перекриття ванільного файла хуків для всіх країн; мод додає лише вставки CHR і HET та перевірки exists. |
| `common/trading_policies/00_trading_policies.txt` | Ванільні торгові політики для всіх країн; переважно переформатування |
| `decisions/Estates.txt` | Ванільні рішення про стани всього світу; змінено 5 рядків заради сумісності з реформами козаків мода. |
| `decisions/Russia.txt` | Ванільні рішення Росії: Петербург, патріархат, горілка, кріпацтво; мод додав дві умови дати й інституції. |
| `decisions/RussianNation.txt` | Ванільне утворення Росії; мод обрізав постійні претензії й переносить виконані київські місії Москви. |
| `events/RandomEvents.txt` | Ванільні випадкові події для всіх країн. З 181 змінено одну, 728: претензії на суперників. |
| `history/advisors/PolandRussia.txt` | Перенесені з ванілі без тематичних змін: Рубльов, Коперник, Меншиков, Ломоносов. |
| `history/diplomacy/Baltic_alliances.txt` | Ванільні союзи Балтики; мод лише переніс звідси васалітет Січі в інший файл. |
| `history/diplomacy/Russian_alliances.txt` | Ванільні союзи Росії від Пскова до Наполеона; прибрано тільки васалітет Січі. |
| `missions/DOM_Russia_Missions.txt` | Ванільне дерево Московії, Новгорода й Росії; мод розгорнув макроси й зробив претензії тимчасовими. |
| `missions/WoC_Austrian_Missions.txt` | Ванільне дерево Австрії: імперія, Німеччина, Італія, Балкани; мод додав лише дві галицькі місії. |
| `missions/WoC_Tatar_Missions.txt` | Ванільне дерево татарських держав; мод додав дві руські місії та обмежив ранні претензії Казані. |
