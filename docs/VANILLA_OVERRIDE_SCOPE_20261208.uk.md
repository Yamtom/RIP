# Тематичний перегляд ванільних перекриттів RIP

База порівняння — встановлена EU4 1.37.5.0 та 153 перекриття RIP у ревізії `31dbf653`. Перевіряли різницю між файлами та її споживачів у моді. Спільний з ваніллю вміст повного перекриття потрібний EU4 для відтворення решти файла.

**Доповнення:** після цього аудиту `00_diplomatic_actions.txt` і `00_on_actions.txt`
знову перекрито через помилки контексту у ванільних експорті позик та перевірці
економічних ідей. Генератор зберігає решту встановлених файлів без змін;
повторна перевірка потрібна після оновлення гри.

## Результат

Знято 22 перекриття. У пакеті залишилося 131. Сім вилучених файлів змінювали сторонні війни, шість дублювали ігрові записи без змін, шість змінювали лише розвиток сусідніх земель, ще три підміняли великі таблиці дій, обробників і нагород. Власний ефект культурного об’єднання збережено в окремому файлі.

До теми віднесено історію Русі, Білорусі, Карпат, Січі й чорноморського пограниччя, а також конкретні механіки держав, що взаємодіють з ними. Зміна лише цифр розвитку в Пешті, Сандомирі, Хенцинах, Ковно, Троках і Жемайтії не має виявленої залежності від їхнього значення у RIP. Розвиток земель Полісся і Полоцька залишено як частину регіонального старту. Вільно має власний монумент і є ціллю регіональних місій. Московський торговий центр та етапність російських претензій входять до описаної моделі тиску на Русь. Оцінка належності цих змін до задуму не встановлює їхнього числового балансу.

## Реєстр рішень

У рядках провінцій стрілка показує значення у ванілі та в початковій ревізії RIP. Для вилученого файла після очищення діє перше значення. Наведено основні зміни ігрових даних.

### common

| Вихідний шлях | Рішення | Зміст і підстава |
|---|---|---|
| `common/bookmarks/rise_of_the_ottomans.txt` | Збережено | Початковий екран вибирає закладку RIP замість османської. |
| `common/colonial_regions/00_colonial_regions.txt` | Збережено | Русинські назви колоній для культур діаспори. Інші назви надходять із ванільної таблиці. |
| `common/countries/Chernigov.txt` | Збережено | Дані регіональної держави. Змінені поля — `color`, `leader_names`, `monarch_names`, `ship_names`. |
| `common/countries/Kiev.txt` | Збережено | Дані регіональної держави. Змінені поля — `color`, `leader_names`, `monarch_names`, `revolutionary_colors`, `ship_names`. |
| `common/countries/Polotsk.txt` | Збережено | Дані регіональної держави. Змінені поля — `army_names`, `color`, `fleet_names`, `historical_idea_groups`, `historical_units`, `leader_names`, `monarch_names`, `revolutionary_colors`, `ship_names`. |
| `common/countries/Ukraine.txt` | Збережено | Дані регіональної держави. Змінені поля — `leader_names`, `monarch_names`, `ship_names`. |
| `common/countries/Volyn.txt` | Збережено | Дані регіональної держави. Змінені поля — `color`, `historical_idea_groups`, `leader_names`, `monarch_names`, `ship_names`. |
| `common/countries/Zaporozhie.txt` | Збережено | Дані регіональної держави. Змінені поля — `color`, `leader_names`, `monarch_names`, `revolutionary_colors`, `ship_names`. |
| `common/cultures/00_cultures.txt` | Збережено | Русинські, білоруські й карпатські культури, імена та перехідні групи для об’єднання Русі. |
| `common/estates/01_church.txt` | Збережено | Привілеї церковних шкіл, братств, обрядів та синодів і перевірка західноруської групи. |
| `common/estates/02_nobility.txt` | Збережено | Вплив бояр і привілеї шляхти Чернігова, Галичини та Гетьманату. |
| `common/estates/03_burghers.txt` | Збережено | Русинські культури та привілеї міст, зокрема львівської ставропігії й кагалів. |
| `common/estates/04_cossacks.txt` | Збережено | Козацькі привілеї та розпізнавання реформи Січі. |
| `common/governments/00_governments.txt` | Збережено | Розміщення регіональних реформ у доступних країні рівнях уряду та відповідники для стартів до Dharma. |
| `common/ideas/00_country_ideas.txt` | Очищено | Набори CHR, KIE і ZAZ визначені в окремих файлах RIP. Повернено ванільні коментарі всіх сторонніх наборів. |
| `common/ideas/zz_group_ideas.txt` | Очищено | Власні русинські й козацькі групові ідеї. Повернено ванільні коментарі сторонніх наборів. |
| `common/new_diplomatic_actions/00_diplomatic_actions.txt` | Успадковано з EU4 | Змінювалися кредити у двох ванільних діях обміну знаннями та умова мамлюцького хаджу. Суверенні угоди RIP визначені окремо. |
| `common/on_actions/00_on_actions.txt` | Успадковано з EU4 | Правки стосувалися вугілля, угорських королівських міст і Вегвару. Регіональні обробники завантажуються з окремих файлів RIP. Вилучено також генератор цих двох глобальних перекриттів. |
| `common/religious_conversions/00_religious_conversions.txt` | Очищено | Ваги торговельного навернення для греко-католиків і російського православ’я. Відновлено ванільні коментарі до інших перевірок. |
| `common/scripted_effects/01_scripted_effects_for_on_actions.txt` | Очищено | Три вставки підтримують модифікатори Чернігова та полкового устрою при зміні власника або товару. Решту обробників повернено до ванілі, включно з битвами та пониженням культури. |
| `common/scripted_effects/03_scripted_effects_for_mission_rewards.txt` | Успадковано з EU4 | Ефект rip_create_rus_slavic_culture_group із тим самим ID і тілом перенесено до rip_rus_slavic_culture_effects.txt. Решту нагород, зокрема для Візантії, Австрії, Нідерландів, Османів і Юаню, знову постачає EU4. |
| `common/trading_policies/00_trading_policies.txt` | Очищено | Обмеження ванільного поширення релігії для двох конфесій RIP, які мають власну механіку. Відновлено ванільні приклади в умовах. |

### decisions

| Вихідний шлях | Рішення | Зміст і підстава |
|---|---|---|
| `decisions/Estates.txt` | Збережено | Ванільне рішення про козацький устрій враховує політії Січі та окрему реформу RIP. |
| `decisions/RussianNation.txt` | Збережено | Темп утворення Росії та претензій до земель, за які змагаються руські держави. |
| `decisions/RuthenianNation.txt` | Збережено | Теги, столиця, умови зміни рангу й місій при утворенні Русі. |

### gfx

| Вихідний шлях | Рішення | Зміст і підстава |
|---|---|---|
| `gfx/flags/CHR.tga` | Збережено | Прапор регіональної країни за її ванільним тегом. |
| `gfx/flags/KIE.tga` | Збережено | Прапор регіональної країни за її ванільним тегом. |
| `gfx/flags/VOL.tga` | Збережено | Прапор регіональної країни за її ванільним тегом. |
| `gfx/flags/ZAZ.tga` | Збережено | Прапор регіональної країни за її ванільним тегом. |
| `gfx/interface/country_icon_religion.dds` | Збережено | Атлас конфесій. Ванільні кадри 1–29 збережено, кадри 30–32 потрібні для конфесій RIP. |
| `gfx/interface/icon_religion.dds` | Збережено | Атлас конфесій. Ванільні кадри 1–29 збережено, кадри 30–32 потрібні для конфесій RIP. |
| `gfx/interface/icon_religion_small.dds` | Збережено | Атлас конфесій. Ванільні кадри 1–29 збережено, кадри 30–32 потрібні для конфесій RIP. |
| `gfx/interface/province_view_religion.dds` | Збережено | Атлас конфесій. Ванільні кадри 1–29 збережено, кадри 30–32 потрібні для конфесій RIP. |

### history

| Вихідний шлях | Рішення | Зміст і підстава |
|---|---|---|
| `history/advisors/PolandRussia.txt` | Збережено | Персонажі русько-литовського, польського та козацького середовища, їхні провінції та роки доступності. |
| `history/countries/CHR - Chernigov.txt` | Збережено | Початковий устрій або хронологія регіональної країни. `government/republic`, `add_government_reform/siversk_veche_reform`, `primary_culture/ruthenian`, `historical_friend/GOL`. |
| `history/countries/KIE - Kiev.txt` | Збережено | Початковий устрій або хронологія регіональної країни. `add_government_reform/ruthenian_principality_reform`, `government_rank/2`, `historical_friend/LIT`, `historical_friend/NOV`. |
| `history/countries/NOV - Novgorod.txt` | Збережено | Шемяка, Борецький і Казимир належать до задокументованої новгородсько-заліської кампанії RIP. Ідентифікація та роки служби частини командирів залишаються відкритим питанням історичного аудиту. |
| `history/countries/OKA - Oka.txt` | Збережено | Початковий устрій або хронологія регіональної країни. `primary_culture/ruthenian`. |
| `history/countries/PLT - Polotsk.txt` | Успадковано з EU4 | Ті самі уряд, культура й решта записів, що у ванільній історії цього тегу. |
| `history/countries/RYA - Ryazan.txt` | Успадковано з EU4 | Ті самі уряд, культура й решта записів, що у ванільній історії цього тегу. |
| `history/countries/SMO - Smolensk.txt` | Збережено | Початковий устрій або хронологія регіональної країни. `primary_culture/byelorussian`. |
| `history/countries/UKR - Ukraine.txt` | Успадковано з EU4 | Ті самі уряд, культура й решта записів, що у ванільній історії цього тегу. |
| `history/countries/VOL - Volyn.txt` | Збережено | Початковий устрій або хронологія регіональної країни. `government_rank/2`, `religion/orthodox`, `historical_friend/LIT`, `historical_friend/POL`. |
| `history/countries/ZAZ - Zaporozhie.txt` | Збережено | Початковий устрій або хронологія регіональної країни. `add_government_reform/rip_cossacks_reform`, `government_rank/1`, `add_country_modifier/name/"frontier_military_culture"`, `add_country_modifier/duration/-1`. |
| `history/diplomacy/Baltic_alliances.txt` | Збережено | Усунення дубля польського та коронного васалітету ZAZ дає змогу відтворити окрему хронологію Січі. |
| `history/diplomacy/Russian_alliances.txt` | Очищено | Усунення ванільного васалітету RUS–ZAZ дає місце козацькій хронології RIP. Початок васалітету MOS–PRM повернено на 1 січня 1444 року. |
| `history/provinces/153 - Pest.txt` | Успадковано з EU4 | Повернено ванільний розвиток. base_tax 5 → 6. |
| `history/provinces/162 - Zemplen.txt` | Збережено | `add_core/UZH`. base_tax 3 → 4, base_production 2 → 3. |
| `history/provinces/1756 - Budjak.txt` | Збережено | `1484.8.5/owner/TUR`; `1484.8.5/add_core/TUR`; `1484.8.5/capital/"Akkerman"`. |
| `history/provinces/1936 - Kovno.txt` | Успадковано з EU4 | Повернено ванільний розвиток. base_tax 3 → 4, base_production 3 → 4, base_manpower 1 → 2. |
| `history/provinces/1937 - Grodno.txt` | Збережено | `1444.11.1/owner/LIT`; `1444.11.1/add_core/VLN`. base_tax 2 → 4, base_production 2 → 4, base_manpower 1 → 3. |
| `history/provinces/1940 - Belz.txt` | Збережено | `1444.11.1/owner/MAZ`; `1444.11.1/add_core/HLC`. base_tax 4 → 5, base_production 3 → 4, base_manpower 2 → 4. |
| `history/provinces/1941 - Turov.txt` | Збережено | `culture/ruthenian`; `add_core/KIE`; `add_core/TRV`; `1444.11.1/owner/KIE`. |
| `history/provinces/1942 - Zhytomyr.txt` | Збережено | `1444.11.1/owner/KIE`; `1667.1.30/owner/PDL`; `1667.1.30/add_core/PDL`; `1676.10.16/owner/PLC`. base_tax 1 → 2, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/1943 - Bratslav.txt` | Збережено | `add_core/PDL`; `1444.11.1/owner/KIE`; `1667.1.30/owner/PDL`. base_tax 2 → 4, base_production 3 → 5, base_manpower 2 → 4. |
| `history/provinces/1944 - Cherkasy.txt` | Збережено | `1444.11.1/owner/KIE`; `1648.1.1/add_core/HET`; `1648.1.1/capital/"Chyhyryn"`; `1648.6.1/owner/HET`. base_tax 1 → 2, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/1945 - Novgorod-Seversky.txt` | Збережено | `culture/ruthenian`; `capital/"Novgorod-Siversky"`; `add_core/KHK`; `1444.11.1/owner/CHR`. base_tax 1 → 2, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/1952 - Maramaros.txt` | Збережено | `owner/UZH`; `culture/rusyn`; `trade_goods/salt`; `add_core/UZH`. base_tax 2 → 4, base_production 2 → 4, base_manpower 1 → 3. |
| `history/provinces/1974 - Yedishkul.txt` | Збережено | `capital/"Islam-Kermen"`; `1711.7.21/add_core/ZAZ`; `1778.6.18/capital/"Kherson"`; `1783.4.8/culture/ruthenian`. base_tax 4 → 3, base_production 4 → 3. |
| `history/provinces/2405 - Bendery.txt` | Збережено | `capital/"Tighina"`; `1538.9.1/owner/TUR`; `1538.9.1/add_core/TUR`; `1538.9.1/capital/"Bender"`. |
| `history/provinces/2406 - Ingil.txt` | Збережено | `1444.11.1/owner/ZAZ`; `1775.6.5/owner/RUS`; `1775.6.5/add_core/RUS`. base_tax 1 → 2, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/2407 - Pereyaslav.txt` | Збережено | `capital/"Pereiaslav"`; `add_core/PRL`; `1444.11.1/owner/CHR`; `1648.1.1/add_core/HET`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/2408 - Lipetsk.txt` | Збережено | `add_core/KHK`; `add_core/IZM`. |
| `history/provinces/2409 - Bahmut.txt` | Збережено | `1676.1.1/capital/"Tor"`; `1676.1.1/culture/ruthenian`; `1676.1.1/religion/orthodox`; `1701.1.1/capital/"Bahmut"`. |
| `history/provinces/2410 - Theodoro.txt` | Збережено | `capital/"Mangup"`; `1784.2.21/capital/"Sevastopol"`. |
| `history/provinces/2411 - Mansur.txt` | Збережено | `1555.1.1/capital/"Samar"`; `1635.7.1/capital/"Kodak"`; `1734.6.1/owner/ZAZ`; `1775.6.5/owner/RUS`. |
| `history/provinces/2412 - Kyzyl-Yar.txt` | Збережено | `1734.6.1/add_core/ZAZ`; `1774.7.21/add_core/RUS`; `1778.7.28/capital/"Mariupol"`; `1778.7.28/culture/ruthenian`. base_tax 4 → 3, base_production 4 → 3, base_manpower 3 → 2. |
| `history/provinces/2413 - Tyn.txt` | Збережено | `1761.9.23/capital/"Rostov"`. |
| `history/provinces/2414 - Azaraba.txt` | Збережено | `1783.4.8/owner/RUS`; `1783.4.8/add_core/RUS`; `1793.8.15/culture/ruthenian`; `1793.8.15/religion/orthodox`. base_production 3 → 2. |
| `history/provinces/2424 - Peremyshl.txt` | Збережено | `add_core/HLC`; `1439.11.1/owner/HLC`. base_tax 3 → 5, base_production 3 → 5, base_manpower 1 → 2. |
| `history/provinces/2447 - Mantrega.txt` | Збережено | `1792.8.25/capital/"Taman"`; `1792.8.25/culture/ruthenian`; `1792.8.25/religion/orthodox`. |
| `history/provinces/259 - Sandomierz.txt` | Успадковано з EU4 | Повернено ванільний розвиток. base_tax 4 → 5, base_production 4 → 5, base_manpower 1 → 2. |
| `history/provinces/260 - Lublin.txt` | Збережено | `1444.11.1/owner/POL`; `1444.11.1/add_core/VLN`. base_tax 5 → 6, base_production 5 → 6, base_manpower 3 → 4. |
| `history/provinces/261 - Halicz.txt` | Збережено | `add_core/HLC`; `1439.11.1/owner/HLC`. base_tax 3 → 4, base_production 3 → 4, base_manpower 2 → 4. |
| `history/provinces/269 - Podlasia.txt` | Збережено | `culture/ruthenian`; `capital/"Bialystok"`; `1444.11.1/owner/LIT`; `1444.11.1/add_core/VLN`. base_tax 5 → 7, base_production 5 → 7, base_manpower 3 → 5. |
| `history/provinces/270 - Troki.txt` | Успадковано з EU4 | Повернено ванільний розвиток. base_tax 3 → 4, base_production 3 → 4, base_manpower 2 → 3. |
| `history/provinces/271 - Samogitia.txt` | Успадковано з EU4 | Повернено ванільний розвиток. base_tax 2 → 3, base_production 2 → 3, base_manpower 2 → 3. |
| `history/provinces/272 - Lithuania.txt` | Збережено | Регіональний розвиток. base_tax 5 → 6, base_production 5 → 6, base_manpower 3 → 4. |
| `history/provinces/275 - Polotsk.txt` | Збережено | `owner/PLT`. base_tax 4 → 5, base_production 4 → 5, base_manpower 1 → 2. |
| `history/provinces/276 - Minsk.txt` | Збережено | `add_core/MSK`. base_tax 3 → 4, base_production 3 → 4, base_manpower 1 → 2. |
| `history/provinces/277 - Brest.txt` | Збережено | `culture/ruthenian`; `add_core/VLN`; `1439.11.1/owner/VLN`. |
| `history/provinces/278 - Pinsk.txt` | Збережено | Регіональний розвиток. base_tax 3 → 4, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/279 - Volhynia.txt` | Збережено | `add_core/VLN`; `1439.11.1/owner/VLN`. base_tax 4 → 6, base_production 4 → 6, base_manpower 2 → 4. |
| `history/provinces/280 - Kiev.txt` | Збережено | `capital/"Kyiv"`; `1444.11.1/owner/KIE`; `1648.1.1/add_core/HET`; `1648.6.1/owner/HET`. base_tax 4 → 6, base_production 4 → 6, base_manpower 2 → 4. |
| `history/provinces/281 - Kamienec.txt` | Збережено | `capital/"Kamianec"`; `add_core/HLC`; `add_core/PDL`; `1439.11.1/owner/HLC`. base_tax 2 → 3, base_production 2 → 3. |
| `history/provinces/282 - Yedisan.txt` | Збережено | `1444.11.1/owner/ZAZ`; `1792.1.9/capital/"Ochakiv"`; `1794.1.1/capital/"Odesa"`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/283 - Zaporozhia.txt` | Збережено | `1444.11.1/owner/ZAZ`; `1569.7.1/owner/PLC`; `1569.7.1/add_core/PLC`; `1628.1.1/capital/"Mykytyn Sich"`. base_tax 1 → 2, base_production 1 → 2, base_manpower 2 → 3. |
| `history/provinces/286 - Azow.txt` | Збережено | Право Січі на Азов зникає після її ліквідації 1775 року. З 1783 року риба замінює попередній товар у сценарії чорноморської торгівлі. |
| `history/provinces/287 - Kouban.txt` | Збережено | `capital/"Qopil"`; `1783.4.8/owner/RUS`; `1783.4.8/add_core/RUS`; `1793.8.15/religion/orthodox`. |
| `history/provinces/288 - Cherkassk.txt` | Збережено | `capital/"Bela Vezha"`; `1570.1.1/capital/"Cherkassk"`; `1805.5.29/capital/"Novocherkassk"`. |
| `history/provinces/289 - Chernigov.txt` | Збережено | `culture/ruthenian`; `capital/"Chernihiv"`; `add_core/KHK`; `1444.11.1/owner/CHR`. |
| `history/provinces/290 - Poltava.txt` | Збережено | `add_core/PRL`; `1444.11.1/owner/CHR`; `1648.1.1/add_core/HET`; `1648.6.1/owner/HET`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/291 - Kharkov.txt` | Збережено | `culture/ruthenian`; `add_core/KHK`; `1444.11.1/owner/CHR`; `1444.11.1/add_core/CHR`. |
| `history/provinces/292 - Mogilyov.txt` | Збережено | Регіональний розвиток. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/293 - Smolensk.txt` | Збережено | `culture/byelorussian`. base_tax 4 → 5, base_production 4 → 5, base_manpower 1 → 2. |
| `history/provinces/295 - Moskva.txt` | Збережено | Зменшує стартові ресурси конкурента руських держав. Центр торгівлі 2 → 1, base_tax 6 → 5, base_production 6 → 5, base_manpower 5 → 4. |
| `history/provinces/2959 - Tarnow.txt` | Збережено | `1444.11.1/owner/POL`; `1444.11.1/add_core/HLC`. |
| `history/provinces/2960 - Sadecki.txt` | Збережено | `1444.11.1/owner/POL`; `1444.11.1/add_core/HLC`. base_tax 6 → 8, base_production 6 → 8, base_manpower 2 → 4. |
| `history/provinces/2961 - Lwow.txt` | Збережено | `capital/"Lviv"`; `add_core/HLC`; `1439.11.1/owner/HLC`. base_manpower 2 → 3. |
| `history/provinces/2962 - Rowne.txt` | Збережено | `capital/"Rivne"`; `add_core/VLN`; `1439.11.1/owner/VLN`. base_tax 1 → 2, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/297 - Bryansk.txt` | Збережено | `culture/ruthenian`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/298 - Kursk.txt` | Збережено | `culture/ruthenian`; `add_core/KHK`; `add_core/OKH`; `1444.11.1/owner/CHR`. |
| `history/provinces/299 - Voronezh.txt` | Збережено | `add_core/KHK`; `add_core/SMY`. |
| `history/provinces/300 - Tula.txt` | Успадковано з EU4 | Після вилучення коментарів і пробільних символів записи збігаються. Тест культури читає ефективну провінцію з гри. |
| `history/provinces/301 - Ryazan.txt` | Успадковано з EU4 | Після вилучення коментарів і пробільних символів записи збігаються. Тест культури читає ефективну провінцію з гри. |
| `history/provinces/4115 - Mazyr.txt` | Збережено | `add_core/TRV`. base_tax 2 → 3, base_production 2 → 3, base_manpower 2 → 3. |
| `history/provinces/4116 - Upper Oka.txt` | Збережено | `culture/ruthenian`. |
| `history/provinces/4242 - Ula.txt` | Збережено | `add_core/VTB`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/4243 - Toropets.txt` | Збережено | Регіональний розвиток. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/4244 - Starodub.txt` | Збережено | `culture/ruthenian`; `add_core/CHR`; `1444.11.1/owner/CHR`. base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/4245 - Vyazma.txt` | Збережено | `culture/byelorussian`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/4246 - Mstislav.txt` | Збережено | `add_core/MSL`. base_tax 1 → 2, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/4247 - Owrucz.txt` | Збережено | `1444.11.1/owner/KIE`; `1667.1.30/owner/PDL`; `1667.1.30/add_core/PDL`; `1676.10.16/owner/PLC`. base_tax 1 → 2, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/4255 - Pronsk.txt` | Успадковано з EU4 | Після вилучення коментарів і пробільних символів записи збігаються. Тест культури читає ефективну провінцію з гри. |
| `history/provinces/4527 - Checiny.txt` | Успадковано з EU4 | Повернено ванільний розвиток. base_tax 3 → 4, base_production 2 → 3, base_manpower 2 → 3. |
| `history/provinces/4536 - Lida.txt` | Збережено | Регіональний розвиток. base_tax 2 → 3, base_production 2 → 3, base_manpower 2 → 3. |
| `history/provinces/4537 - Nowogrodek.txt` | Збережено | Регіональний розвиток. base_tax 2 → 3, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/4538 - Chelm.txt` | Збережено | `owner/VLN`; `add_core/VLN`; `1439.11.1/owner/VLN`. |
| `history/provinces/4539 - Kremenets.txt` | Збережено | `add_core/VLN`; `1439.11.1/owner/VLN`. base_tax 1 → 2, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/4540 - Winnica.txt` | Збережено | `add_core/PDL`; `1444.11.1/owner/KIE`; `1667.1.30/owner/PDL`. base_tax 1 → 2, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/4541 - Drohobycz.txt` | Збережено | `owner/HLC`; `add_core/HLC`. base_production 2 → 3. |
| `history/provinces/4542 - Lubnie.txt` | Збережено | `add_core/PRL`; `1444.11.1/owner/CHR`; `1648.1.1/add_core/HET`; `1648.1.1/add_core/ZAZ`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/provinces/4543 - Rylsk.txt` | Збережено | `culture/ruthenian`; `add_core/KHK`; `1444.11.1/owner/CHR`. |
| `history/provinces/4544 - Bobrujsk.txt` | Збережено | Регіональний розвиток. base_tax 1 → 2, base_production 1 → 2, base_manpower 1 → 2. |
| `history/provinces/4545 - Sluck.txt` | Збережено | `add_core/MSK`. base_tax 2 → 3, base_production 3 → 4, base_manpower 1 → 2. |
| `history/provinces/4706 - Tolcu.txt` | Збережено | `1778.1.1/owner/ZAZ`; `1778.1.1/add_core/ZAZ`; `1778.1.1/capital/"Dunavets"`. |
| `history/provinces/771 - Vitebsk.txt` | Збережено | `add_core/VTB`. base_tax 2 → 3, base_production 2 → 3, base_manpower 1 → 2. |
| `history/wars/CrusadeOfVarna.txt` | Успадковано з EU4 | Єдина зміна закривала участь MOL у ванільній війні. Участі держав RIP вона не додавала. |
| `history/wars/FifthRussoTurkishWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1806.1.1/add_defender/ZAZ`, `1812.5.28/rem_defender/ZAZ`. |
| `history/wars/FirstMuscoviteLithuanianWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1486.1.1/add_defender/OKA`, `1494.1.1/rem_defender/OKA`. |
| `history/wars/FourthRussoTurkishWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1787.8.24/add_attacker/ZAZ`, `1792.1.9/rem_attacker/ZAZ`. |
| `history/wars/FrancoItalianWar.txt` | Успадковано з EU4 | Зі складу учасників вилучалася Сілезія. |
| `history/wars/GreatNordicWar.txt` | Збережено | Перехід HET і ZAZ між сторонами до й після Полтави; збережено ASCII-імена Rehnskiold і Stromstierna для сумісності UTF-8 файла з CP1252-парсером EU4. |
| `history/wars/LivonianWar.txt` | Успадковано з EU4 | Замінювався Тевтонський орден Пруссією і переносилася дата вступу Курляндії. |
| `history/wars/OttomanCommonwealthWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1672.6.4/add_attacker/PDL`, `1676.9.19/rem_attacker/PDL`. |
| `history/wars/PolishMuscoviteWar.txt` | Успадковано з EU4 | Замінювалися прусський учасник та ім’я командира під Клушином. Власних учасників чи битв RIP зміна не вводила. |
| `history/wars/RussoTurkishWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1676.11.1/add_defender/HET`, `1676.11.1/add_defender/ZAZ`, `1677.6.29/add_attacker/PDL`, `1681.1.3/rem_attacker/PDL`. |
| `history/wars/SecondMuscoviteLithuanianWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1500.5.1/add_attacker/CHR`, `1503.3.21/rem_attacker/CHR`. |
| `history/wars/SecondOttomanHungarianWar.txt.txt` | Успадковано з EU4 | Єдина зміна переносила ванільну ціль війни з провінції 152 у 153. |
| `history/wars/SecondRussuTurkishWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1735.7.1/add_attacker/HET`, `1735.7.1/add_attacker/ZAZ`, `1739.10.3/rem_attacker/HET`, `1739.10.3/rem_attacker/ZAZ`. |
| `history/wars/SmolenskWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1632.6.1/add_defender/ZAZ`, `1634.6.14/rem_defender/ZAZ`. |
| `history/wars/TheDeluge.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1654.1.18/add_attacker/HET`, `1654.1.18/add_attacker/ZAZ`, `1658.9.16/rem_attacker/HET`, `1658.9.16/add_defender/HET`. |
| `history/wars/ThirdRussoTurkishWar.txt` | Збережено | Хронологія участі й цілей у регіональній війні. `1768.9.25/add_defender/ZAZ`, `1774.7.21/rem_defender/ZAZ`. |
| `history/wars/WarOfTheHolyLeague.txt` | Збережено | Участь PDL, HET і ZAZ у коаліціях; збережено ASCII-написання Koprulu для сумісності UTF-8 файла з CP1252-парсером EU4. |
| `history/wars/WarOfThePolishSuccession.txt` | Успадковано з EU4 | Змінювався лише тег Савої на Сардинію-П’ємонт. |
| `history/wars/WarOfTheSixthCoalition.txt` | Успадковано з EU4 | Вилучався Гессен та спрощувалося написання імен західноєвропейських командирів. |

### interface

| Вихідний шлях | Рішення | Зміст і підстава |
|---|---|---|
| `interface/countrygovernmentview.gui` | Очищено | Панелі реформ і стану урядів RIP. Відновлено ванільні коментарі про сторонні віджети. |
| `interface/countryreligionview.gui` | Очищено | Вкладки, церковні ресурси та елементи керування обрядами. Збережено ширину для довгих регіональних назв. Відновлено вихідні коментарі. |
| `interface/parliament.gui` | Збережено | Динамічний заголовок для регіональних парламентів і рад. |
| `interface/provinceview.gui` | Очищено | Провінційна панель обряду та її керування. Відновлено ванільні коментарі про спрайти й подільники. |

### missions

| Вихідний шлях | Рішення | Зміст і підстава |
|---|---|---|
| `missions/DOM_Russia_Missions.txt` | Очищено | Київська митрополія, інтеграція конфесій і діаспори, об’єднання культур та поетапні претензії конкурента Русі. Для підкорення Скандинавії, закріпачення, індустріалізації та розпуску стрільців відновлено ванільні тіла місій. |
| `missions/TR_Russian_Minors_Missions.txt` | Збережено | Допуск регіональних князівств і поетапні претензії. Окремі дерева Полоцька й Смоленська не повинні конкурувати із загальним. |
| `missions/WoC_Austrian_Missions.txt` | Збережено | Місія про галицьких русинів залежить від hab_galicia. Регресійна перевірка вилучає додану місію й порівнює решту дерева з ванільним. |
| `missions/WoC_Tatar_Missions.txt` | Додано 15.12.2026 | «Русинські ярлики» стоять у колонці 3, рядок 4, під `tatars_raid_ruthenia`; «Дніпровська данина» — у колонці 1, рядок 5, під «Ярликами». Регресійна перевірка (`woc_tatar_problems`) вилучає ці дві місії й порівнює решту файла з ванільним. |

## Перевірка

Із 178 перевірок 175 пройшли, 3 пропущено повністю або частково, провалів немає. Пропуски стосуються зовнішніх матеріалів дослідження єпархій, архівної версії 1.30.3 та двох нечитабельних ZIP-архівів DLC.

Шляхи й контрольні суми залишених перекриттів перевіряє `tests/check_vanilla_overrides_manifest.py` щодо встановленої гри. Генератори ідей та інтерфейсу перевірено після повторної генерації. Кодування перевірено для 1094 файлів, порушень немає. Дужки Clausewitz збалансовані. Сценарний аналізатор повідомив 0 помилок і 293 попередження.

Зіставлено всі 90 ефектів у `01_scripted_effects_for_on_actions.txt`. Ігрові відмінності від ванілі зосереджено у двох обробниках зміни власника провінції та її товару. Тіло перенесеного ефекту культурного об’єднання збігається з вихідною ревізією за всіма елементами скрипту. Тест місій засвідчив, що 26 серій DOM відповідають ванільним поза 18 переглянутими місіями.

Спробу ізольованого запуску через `tools/run_authenticity_smoke.ps1` зупинила політика Windows до старту EU4. Завантаження кампанії та поведінка ШІ для цих змін залишаються неперевіреними.
