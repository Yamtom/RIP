# Глосарій стилю й топонімів

> **Частину цих правил перевіряє тест.** `tests/check_glossary.py` шукає в
> англійській локалізації заборонені написання з розділів 1 і 2 та заборонені
> слова з розділу 3 і завершується кодом 1, коли їх знаходить, тож його
> ставлять на гейт злиття. Самого документа тест не читає: списки вписано в
> його код, тому змінюйте обидва разом. Решту правил перевіряє людина.
>
> Звірено 2026-08-17: п'ять правил розділу 1 — Halych/Galich, Kamianets,
> Vilnius/Wilno, Kraków/Cracow і «the Porte» — були в таблиці, але тест їх не
> перевіряв. Саме тому в `ZAZ_HET_missions` уціліло «neither Moscow nor
> Istanbul». Виправлено, правила додано до тесту.
>
> Звірено 2026-11-28: тест пропускав «Zaporizhia» й «Lwów» через помилки у двох
> шаблонах і не бачив слова, перед яким стоїть код кольору (`§YMilitarised`).
> Усі три виправлено. Тест спершу перевіряє себе на зразках і лише потім читає
> локалізацію.

Написання й терміни нижче — це те, що мод уже вживає в переважній більшості
випадків. Файл фіксує вибір, щоб наступний автор не виводив його наново, а
рецензент відрізняв свідомий варіант від описки. Числа — кількість входжень в
англійській локалізації на час запису.

Мова-джерело — англійська. Французьку, німецьку й іспанську локалізацію
перенесено з неї в `localisation/` та тегові файли перекриття
(`localisation/replace/RIP_<OWNER>_<ENTITY>_l_<lang>.yml`), тож будь-яка зміна
починається в англійській. Переклад змінює перекладач. Дослівну англійську
копію, збігу якої з оригіналом вимагає перевірка, оновлюють тим самим комітом,
що й оригінал. Як перекладати — у розділі 3c.

---

## 1. Топоніми

Українські форми для місць на власній території мода; усталені англійські —
для річок і для того, що поза нею. Саме тому *Kyiv* стоїть поруч із *Dnieper*
без суперечності: місто наше й нам його називати, а річка має англійську назву,
старшу за мод.

| Вживати | Не вживати | Примітка |
|---|---|---|
| Kyiv, Kyivan | Kiev, Kievan | 156 : 4 перед редагуванням; поодинокі виправлено |
| Lviv | Lwów, Lvov, Lemberg | 24 : 0 |
| Chernihiv | Chernigov | 77 : 0 |
| Kharkiv | Kharkov | у прозі. Назва країни `KHK` тепер теж «Kharkiv»; «Host» уже не входить у сталу назву, а додається динамічно, див. §4 |
| Halych | Galich | 24 : 0 |
| Kamianets | Kamieniec, Kamenets | 13 : 0 |
| Podillia | Podolia | у прозі. **Назва країни POD лишається «Podolia»** — див. §4 |
| Volhynia | Volyn | у прозі. **Назва країни VLN лишається «Volyn»** — див. §4 |
| Bratslav | Braclaw, Bracław | польську форму прибрано |
| Zaporozhia, Zaporozhian | Zaporizhia, Zaporizhzhia, Zaporogian | за `ZAZ:0 "Zaporozhia"` — проста назва без «Host», див. §4; ванільну назву ареї перекрито так само |
| Dnieper | Dnipro, Dniepr | усталена англійська назва річки |
| Vilnius | Wilno, Vilna | 19 : 0 |
| Kraków | Cracow | 17 : 0 |
| the Porte | Sublime Porte, Istanbul | про османський уряд |
| Moscow | Moskva | місто поза власною територією мода |
| Rus' | Rus | з апострофом і в назвах: *Kyivan Rus'*, *Nova Rus'* |
| Khust | Huszt | прикметник *Khustian*; угорська форма лишається в назвах провінцій для HUN |
| Kaffa | Caffa | |
| Volga Bulgar | Volga-Bolgar, Volga Bolgar, Bolgars | народ і держава; місто зветься *Bolgar* |
| Pereiaslav | Pereyaslav | |
| Cherkasy | Cherkassy | |
| Poltava | Poltawa | |
| Uzhhorod | Uzhgorod | |
| Peremyshl | Przemyśl, Przemysl | |
| Galicia-Lodomeria | Galician-Lodomeria | *Galicia* — край, *Halych* — місто й тег; тест цього розрізнення не ловить |
| Polotsk, Turov, Mstislavl | Polatsk, Turau, Mstsislau | білоруські форми лишаються в білоруській гілці, див. §4 |
| Navahrudak | Navahroudak, Novogrudok, Nowogródek | |

Особи й роди передано з української:

| Вживати | Не вживати |
|---|---|
| Khmelnytsky | Khmelnytski, Khmelnitsky |
| Mazepa | Mazeppa |
| Mohyla | Mogila |
| Ostrozky | Ostrogski, Ostrozkyi |
| Sanhushko | Sanguszko |
| Chortoryisky | Chartoryisky, Czartoryski |
| Olelkovych | Olelkovich |

Назви козацької фракції (*Starshyna*, *Hetmany*) та двору (*boyars*, *Boyary*)
ще не зведено: це назви фракцій, і вибір лишається за автором.

Культурна колоніальна назва `RIP_COLONIAL_CANADA_RUTHENIAN` має форму
**Nova Volyn** як власну руську назву. Це окремий виняток для назви держави та
трьох рядків місії `rip_colonize_canada_*`; в англійській оповідній прозі
правило **Volhynia** лишається чинним.

## 2. Інституції та уряди

Не підміняйте установи англійськими абстракціями. «The Rada elects the
hetman» несе світ; «democratic traditions» — ні. Саме така підміна була найбільшою вадою
тону в моді, і через неї цей розділ існує.

| Термін | Означає | Примітка |
|---|---|---|
| **Kish** | усе військо; табір за порогами | сама установа |
| **Kosh Otaman** | його виборний голова | завжди *Kosh*, ніколи *Kish Otaman* |
| **Rada** | рада; **Sich Rada**, **General Rada**, **Great Rada** | |
| **bulava** | гетьманська булава, а отже й сам уряд | «the bulava passes by acclamation» |
| **starshyna** | старшина, що переростає у шляхту | |
| **sotnia** | сотня і округа, з якої вона набирається | не *sotnya* |
| **register** | королівський реєстр козаків на платні | головний важіль козацької політики |
| **sloboda** | поселення, вільне від панщини; мн. *slobodas* | |
| **palanka**, **zimovnyk** | січова паланка; зимівник | |
| **chaika**, мн. **chaiky** | січові річкові човни | |
| **otaman** | виборний старшина | не *ataman* |
| **voivode**, **voivodeship** | воєвода, воєводство | |
| **sejmik** | місцевий сеймик | з малої; **Sejm** — з великої |
| **szlachta**, **magnate** | шляхта Речі Посполитої та її магнатські роди | |
| **starosta** | королівський староста | чия влада уривається біля Січі |
| **Magdeburg law** | міський привілей | «chartered towns», а не «urban self-government» |
| **yasyr** | бранці, захоплені під час набігу | |
| **metropolitan**, **brotherhood** | київська митрополія; братства зі школами й друкарнями | |

## 3. Регістр

Взірець — описи реформ VLN і HLC:

> Chartered towns exercise municipal self-government under the protections of
> Magdeburg law.
>
> The Sich Rada still gathers to guard Cossack privileges, yet the hetman's
> bulava now commands lasting authority.

Одне-два речення. Названа установа замість загальної категорії. Сухе твердження
замість присуду. Звідси шість правил:

1. **Називайте річ.** Не «democratic traditions», а «the Rada elects the
   hetman, and the bulava passes by acclamation». Конкретна подробиця займає
   стільки ж знаків, а з неї виростає світ.
2. **Жодних дат, за які текст не ручається.** Подія, що оголошує 1596 рік, а
   настає 1631-го, руйнує власну рамку. Минулу дію назвати роком можна («the
   oath of 1573»), теперішню — ніколи.
3. **Наслідок, а не оцінка.** Не «this brings civilization and prestige», а:

   > at Kraków our sons learn Latin and law; they come home in Polish dress,
   > and some come home Catholic
4. **Закінчуйте сухим застереженням.** Почерк Paradox — тінь сумніву, а не
   фанфари:

   > Whether the parishes will hear it that way is another matter.
   > A list serves whoever holds it.
   > Two of the three usually suffice.
5. **Варіанти — це голос ради.** Коротко й наказово: «Let the Sich stand
   surety for the old rite», а не «Support the Orthodox resistance». Типова
   довжина варіанта в моді — чотири слова; дотримуйтеся її.
6. **Претензія — голос двору, а не оповідача.** «Право й обов'язок збирати
   руські землі» чи «покликання Третього Риму» — позиція канцелярії або
   церковної партії: «the chancery and the court clergy hold that…», «the court
   clergy call it…», «other courts call this pretension». Атмосфера лишається,
   а політична претензія не видається за незаперечний факт. Це правило
   перевіряє людина: тест його не ловить.

Уникайте: `identity`, `democracy`/`democratic`, `ethnic`, `ideology` — це
соціологія XX століття, і кожне слово траплялося у 15–70 разів частіше, ніж у
ванілі, доки їх не замінили. Так само не пускайте `progressive`, `human rights`,
`citizenship`, `geopolitical`. Замість них називайте того, хто просить чи
заперечує (кагал, сеймик, магістрат, духовенство), і право, про яке йдеться.

Тест відхиляє й слова, молодші за добу гри:

| Не вживати | Натомість |
|---|---|
| `autocracy`, `autocrat`, `autocratic` | хто править і з чийого права: «the Grand Prince of Moscow», «rule without the Rada's consent» |
| `conservative`, `reactionary` | хто заперечує і що боронить |
| `industrial`, `industrialisation` | мануфактури, залізоробні, майстерні |
| `infrastructure`, `logistics`, `sustainable` | дороги, пристані, склади, обоз, церковні фундації |
| `guerrilla`, `partisan` | засідки, набіги з лісу |
| `militarised`, `militarisation` | озброєний кордон, більше людей під зброєю |
| `nationalism`, `national awakening` / `revival` / `consciousness` / `character` | відродження письменства, шкіл, братств; ігрова величина зветься *Separatism* |
| `multicultural`, `diversity`, `ethnogenesis` | назвати народи й віровизнання |
| `intellectuals`, `imperialists` | учені; імперії або держава на ім'я |
| `freedom of movement` | право переселитися, покинути маєток |
| `Constitutional Assembly`, `Josephine`, `Kryvbas` | Великий сейм; галицький кадастр; залізоробні на Інгульці |
| `commissar`, `Premier`, `People's Republic`, `shogun` | уряд цієї доби й цієї країни (розділ 3a) |

Старші слова, які ваніль уживає сама (`revolution`, `bureaucracy`,
`centralise`, `mobilise`, `modern`, `secular`), тест не чіпає: за ними стежить
людина.

Жодних знаків оклику — ні в описах, ні в назвах, ні у варіантах, і жодних гасел,
що починаються з `Long live`, `Glory to`, `Death to`. Варіант — це наказ ради, а
не вигук із майдану. Тест відхиляє кожен «!» поза кодами кольору; ванільні тексти
в перекриттях `vanilla_spelling` лишаються як у ванілі. Жодних згадок про те,
чого за тієї доби ще не було.

## 3a. Назви реформ

Взірець — ваніль, а не власна вигадка. Три її звички варто перейняти:

1. **Кожне повнозначне слово — з великої літери.** «Boyar Rada», не «Boyar
   elite». Ваніль не знає назв у стилі речення; мод мав дев'ять таких.
2. **Рідний термін лишається неперекладеним, коли він і є установою.** Ваніль
   пише `Iqta`, `Devshirme System`, `Tysyatsky Office`, `Namestnik Office`,
   `Legislative Sejm`, `Veche Republic` — і вже має `Sich Rada` та
   `Ruthenian Tsardom`. Отже `Rada`, `veche`, `udil`, `Cesarstvo` не
   потребують англійського відповідника — і не варто замінювати їх ближчим
   англійським синонімом, як це сталося з «Kyivan Cesarstvo».
3. **Не позичайте чужої доби й чужого світу.** Механіка може повторювати
   сьоґунат, назва — ні. І жодних слів, молодших за добу: комісар, прем'єр,
   народна республіка.

Перейменування 18 серпня 2026 року — механіку не змінено, лише назви:

| Ключ | Було | Стало | Чому |
|---|---|---|---|
| `kyivan_shogunate_reform` | Kyivan Shogunate | Kyivan Seniorate | японський термін на руському дворі; сеньйорат — саме той лад, який механіка й описує |
| `uzh_palatial_ruthenian_reform` | Triatomic Palatinate | Palatinate of Three Nations | triatomic — слово про молекули; ідеться про три нації |
| `ruthenian_principality_reform` | Ruthenian principality | Ruthenian Principality | регістр |
| `elected_assemblies_reform` | Elective assemblies | Veche Assemblies | названо установу: віче, а не різновид зборів |
| `boyar_elite_reform` | Boyar elite | Boyar Rada | боярська дума — установа Москви; тут князеві радить рада |
| `sacred_regulation_reform` | Sacred law | Sacred Law | регістр |
| `patriarch_engagement_reform` | Choose of Saints | Blessing of the Patriarch | «Choose of Saints» — ламана англійська |
| `merchant_nobility_reform` | Merchant nobility | Merchant Nobility | регістр |
| `open_trading_ports_reform` | Open trading ports | Open Trading Ports | регістр |
| `assembly_houses_reform` | Residents' assembly | Burgher Assemblies | названо станову громаду міщан, а не «мешканців» |
| `considerable_bloodline_reform` | Great Dynasty | Unbroken Dynasty | ідеться про безперервність лінії, а не про велич роду |
| `representation_monarchy_reform` | Representation in the monarchy | Crown and Estates | корона й стани — те, що реформа справді врівноважує |
| `legislative_rada_reform` | Legislative Viche Reformed | Legislative Rada | за взірцем ванільного Legislative Sejm; «Reformed» ні до чого |

**Однакова назва буває навмисною.** Три `ruthenian_factional_empire_*` звуться
однаково, бо це один уряд, що замінює сам себе, коли змінюється панівна пара;
пару називає опис, не заголовок. Перш ніж розрізняти назви, перевірте, чи
реформи не є станами однієї механіки.

Разом із назвами змінено й титули правителів: `SHOGUN` став `SENIOR_KNIAZ`,
`KYIVAN_SHOGUNATE` — `KYIVAN_SENIORATE`, і так усі дев'ять ключів цієї драбини.
Подільські «People's Commissar», «Premier» і «Supreme Commissar» стали
«Citizen-Voivode», «First Consul» і «Consul of the Republic».

**Ключ `PRINCIPALITY` належить ванілі.** Мод перекривав його значенням «The
Principalities», а отже перейменовував ранг кожного ванільного руського
князівства. Тепер рангова назва мода зветься `RUTHENIAN_PRINCIPALITY`, а
ваніль знову каже «Principality».

## 3b. Сцени, минуле й місії

Ці правила взято з розділу «Черговість редактури»
[наративного аудиту](NARRATIVE_AND_LOCALISATION_REVIEW_20261127.uk.md) від
27 листопада 2026 року. Тест їх не ловить, тож перевіряє людина.

1. **Продовження відповідає на зроблений вибір.** Наступна подія говорить саме
   про ту відповідь, яку дали: відкликані статті не доходять до другої сторони
   як ратифіковані, а пропозицію викупу отримує той, кому її обіцяно. Гроші
   переходять тоді, коли про це сказано в тексті. Кнопка називає те, що справді
   зробить ефект, і звучить від імені країни, яка вирішує: «Accept protection
   and surrender our independence». Проба: після кожного варіанта обидві сторони
   можуть послідовно переказати одну й ту саму історію.
2. **Минуле — лише те, що кампанія вже пережила.** Ретроспективний розділ
   літопису відкривається після пережитої події, а не за самою датою. Ранній
   упорядник дістає тільки той матеріал, який міг знати. Перевіряйте і ранній
   старт (для Гетьманату — 1648 рік), і пізній, коли держава вже пережила
   колегію: кожен епізод, згаданий у минулому часі, має належати минулому,
   доступному гравцеві.
3. **Опис місії розповідає, підказка пояснює.** Скорочуйте службовий голос в
   описі, а точність умов лишайте в підказці: що мати, де саме і яка провінція
   заступає на карті справжнє місце. Номерам провінцій і повторним поясненням
   умовності в описі не місце; одну історичну примітку не дублюють. Приклад —
   пропозиція аудиту для `PDL_khotyn_fortress_desc`, ще не внесена в
   локалізацію. Опис:

   > A garrison at Kamianets can hold the approaches to the Dniester. Give it
   > walls strong enough to last a siege.

   Підказка:

   > Own Kamianets and build a fort there. This province represents the Khotyn
   > frontier.

4. **Художній текст тримається на конкретному іменнику й наслідку.** Взірці:
   - `ZAZ_chaiky_raids_desc` — будова чайки пояснює, чому вона пройде там, де
     галері замало глибини;
   - `uzh_palanok.2.d` — міська рада відповідає, що пристань збудувало місто,
     тож і прибуток із неї має бути міським;
   - `lit_palace.2.d` — перелік речей, винесених із палацу, говорить про втрату
     краще за абстрактне повідомлення про престиж.

   Для історичної травми потрібні людське питання й конкретна відповідальність.
   Так зроблено в батуринській петиції `rip_historical_record.1.d`, де звучить
   запитання «Who will hear their claims?».

## 3c. Переклади

- Перекладайте цілими сценами й маршрутами — від запрошення до останнього
  наслідку. Почніть із невеликої завершеної сцени: вона корисніша за розкидані
  рядки. Великий ланцюг беріть тоді, коли англійський оригінал погоджено.
- Окремо перевіряйте три речі: чи є ключ у мовному каталозі; чи стоїть за ним
  переклад, а не англійська копія; чи на місці підстановки (`[From.GetName]`,
  `$KEY$`). Переклад не має губити державу, яку називає оригінал, особливо в
  дипломатичних варіантах зі змінним адресатом.

## 4. Свідомі винятки

Це має вигляд непослідовності, але нею не є. Не чіпайте їх, хіба що переглядають
саму систему назв.

| Ключ | Значення | Чому |
|---|---|---|
| `VLN` | Volyn | відрізняє князівство від `VOL` «Halycia-Volhynia» |
| `POD` | Podolia | усталена назва тега |
| `DON_ATAMAN_TITLE` | Don Ataman | донський отаман справді *ataman*; правило про *otaman* стосується наших |
| `steppe_raid.11.d` | atamans | рейд із Нижнього Дону, тож це донські отамани |
| `*_belarus`, `RIP_COLONIAL_*_BYELORUSSIAN` | Polatsk, Turau, Mstsislau | білоруська гілка й білоруські колонії говорять власними формами |
| `RIP_shared_ruthenian_vanilla_spelling` | ванільні тексти | мод міняє в них лише написання з розділу 1; заборонені слова та знаки оклику з ванільною прозою не звіряються |
| `*_mechanic_desc` | порожньо | ваніль не описує базові урядові механіки |

**Більше не виняток (перегляд 2026-09-11):** `KHK`, `ZAZ`, `SMY`, `OKH`, `IZM`
раніше мали сталу назву на кшталт «Kharkov Host» / «Sumy Regiment», яка не
змінювалася, хоч би яку реформу мала країна. Тепер базова назва тега —
проста («Kharkiv», «Zaporozhia», «Sumy», «Okhtyrka», «Izium»), а «X Host»
з'являється й зникає динамічно через `rip_cossack_host_name_effect`
(`common/scripted_effects/rip_cossack_host_naming_effects.txt`), доки країна
відповідає тригеру `is_cossack_polity`. Оскільки «Kharkov Host» уже не єдина
вписана в код назва, а частина загальної системи, правопис узгоджено з
правилом розділу 1 (Kharkiv, не Kharkov), а старий виняток скасовано.
`HET` (Hetmanate) до цієї системи свідомо не входить і лишається без змін.

## 5. Де записано рішення

- Перелік із 284 відхилених формулювань, що програли пізнішому файлові під час
  зведення, був у `docs/localisation_duplicate_variants.md`. Файл видалено:
  його замінила перевірка повторюваних ключів у `tests/check_script_layer.py`,
  яка ловить розбіжність одразу, а не постфактум. Кілька варіантів звідти варто
  було б переглянути ще раз (`Viyt` замість `POSADNYK`, `Osavul` замість
  `STARSHYNA_MARSHAL`) — шукайте їх в історії git.
- `tests/dev_tools/` — те, що навмисно тримають поза теками, які завантажує гра.
