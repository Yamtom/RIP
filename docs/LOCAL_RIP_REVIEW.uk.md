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
