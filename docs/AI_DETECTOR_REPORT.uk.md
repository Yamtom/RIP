# Звіт локального ШІ-детектора (Binoculars)

Файл створює `python -B tools/finish_ai_text_audit.py`. Пара моделей: `Qwen/Qwen2.5-3B` і `Qwen/Qwen2.5-3B-Instruct`, 4-bit. Прогін завершено.

Оцінка показує, наскільки текст передбачуваний для мовної моделі. Межу взято з ванільної локалізації EU4 так, щоб нижче неї лежало 5% її текстів. Позначка є підказкою для читача, а не доказом авторства.

## Підсумок за мовами

| Мова | Тексти | Перевірено | Шаблонних | Межа | Позначено | Випадково було б | Відмінність від ванілі |
|---|---|---:|---:|---:|---:|---:|---:|
| english | рядки від 50 слів | 450 з 450 | 1 | 0.898 | 7 з 449 (1.6%) | 2.1%–7.9% | 0.23 (випадково до ±0.04) |
| english | короткі рядки фрагментами | 495 з 495 | 29 | 0.954 | 8 з 466 (1.7%) | 2.0%–8.0% | 0.28 (випадково до ±0.04) |
| french | рядки від 50 слів | 587 з 587 | 0 | 0.884 | 6 з 587 (1.0%) | 2.2%–7.8% | 0.24 (випадково до ±0.04) |
| french | короткі рядки фрагментами | 532 з 532 | 24 | 0.925 | 2 з 508 (0.4%) | 2.0%–8.0% | 0.25 (випадково до ±0.04) |
| german | рядки від 50 слів | 451 з 451 | 0 | 0.865 | 2 з 451 (0.4%) | 2.1%–7.9% | 0.31 (випадково до ±0.04) |
| german | короткі рядки фрагментами | 485 з 485 | 21 | 0.907 | 1 з 464 (0.2%) | 2.0%–8.0% | 0.27 (випадково до ±0.04) |
| spanish | рядки від 50 слів | 698 з 698 | 0 | 0.901 | 27 з 698 (3.9%) | 2.3%–7.7% | 0.42 (випадково до ±0.04) |
| spanish | короткі рядки фрагментами | 546 з 546 | 23 | 0.940 | 19 з 523 (3.6%) | 2.1%–7.9% | 0.45 (випадково до ±0.04) |

- «Випадково було б» – 95-відсотковий діапазон частки для текстів, не відмінних від ванільних. Серед восьми рядків таблиці один може трохи вийти за нього випадково, тож висновок потребує виразного перевищення.
- «Відмінність від ванілі» – імовірність, що випадковий текст мода передбачуваніший за випадковий ванільний. 0,50 означає, що різниці немає; більше – тексти мода передбачуваніші, ближчі до тексту моделі; менше – навпаки, незвичніші для моделі за ваніль (рідкісні назви, стисла мова).
- «Шаблонних» – тексти, де повторюється понад 15% трійок слів. Повтор сам може занижувати оцінку, тому в частки вони не входять; низькі оцінки серед них є в CSV.

## Чутливість детектора

Контрольні тексти написала модель навмисно (`tools/data/ai_text_controls.json`): `default` без вказівок щодо стилю, `eu4` у манері гри. Кожен має близько 100 слів і міряється межею для рядків від 50 слів; для фрагментів із коротких рядків чутливість не виміряно.

| Мова | Стиль контролю | Позначено | Відмінність від ванілі |
|---|---|---:|---:|
| english | default | 2 з 20 (10%) | 0.80 |
| english | eu4 | 0 з 20 (0%) | 0.38 |
| french | default | 4 з 20 (20%) | 0.75 |
| french | eu4 | 0 з 20 (0%) | 0.38 |
| german | default | 0 з 20 (0%) | 0.57 |
| german | eu4 | 0 з 20 (0%) | 0.40 |
| spanish | default | 4 з 20 (20%) | 0.84 |
| spanish | eu4 | 1 з 20 (5%) | 0.54 |

**Детектор пропускає більшість завідомо машинних текстів (english, french, german, spanish).** Мала частка позначених у цих мовах не означає, що ШІ-тексту немає.

## Покриття

| Мова | Слів оцінено | Слів у тексті мода | Неперекладених рядків |
|---|---:|---:|---:|
| english | 130705 (68%) | 193084 | – |
| french | 147140 (67%) | 218779 | 208 |
| german | 128456 (67%) | 190879 | 207 |
| spanish | 159030 (69%) | 232003 | 208 |

Поза оцінкою лишаються рядки до 8 слів, повтори, що різняться лише числами, залишки фрагментів до 70 слів і тексти, що збігаються з ваніллю. «Неперекладені» рядки (від 8 слів) у файлі перекладу дослівно англійські, тому їх оцінено лише раз, англійською.

## Позначені тексти

| Оцінка | Мова | Місце | Супровід | Початок тексту |
|---:|---|---|---|---|
| 0.768 | spanish | [replace/RIP_ZAZ_content_l_spanish.yml:130](../localisation/replace/RIP_ZAZ_content_l_spanish.yml#L130) `desc_zaz_prepped` | вручну | Los cosacos de Zaporozhia siempre están preparados para la batalla. Han perfeccionado sus habilidades en el ar… |
| 0.780 | spanish | [replace/RIP_KRU_content_l_spanish.yml:33](../localisation/replace/RIP_KRU_content_l_spanish.yml#L33) `governmental_disruption_desc` | вручну | Tras las recientes reformas de la monarquía, el Gobierno se ha vuelto cada vez más inestable. La corrupción y … |
| 0.785 | english | [RIP_ZAZ_realm_l_english.yml:656](../localisation/RIP_ZAZ_realm_l_english.yml#L656) `zaz_flavor.3.d` | вручну | Our Cossacks have mastered the art of naval warfare using chaiky - light, fast boats that can navigate rivers … |
| 0.805 | french | [replace/RIP_ZAZ_content_l_french.yml:660](../localisation/replace/RIP_ZAZ_content_l_french.yml#L660) `zaz_flavor.3.d` | вручну | Nos cosaques maîtrisent l'art de la guerre navale à l'aide de chaiky, des bateaux légers et rapides capables d… |
| 0.812 | spanish | [replace/RIP_ZAZ_content_l_spanish.yml:163](../localisation/replace/RIP_ZAZ_content_l_spanish.yml#L163) `desc_zaz_turkish_help` | вручну | Los cosacos de Zaporozhia necesitan urgentemente la ayuda del Imperio Otomano. Nuestros enemigos son numerosos… |
| 0.831 | spanish | [replace/RIP_CHR_content_l_spanish.yml:628](../localisation/replace/RIP_CHR_content_l_spanish.yml#L628) `chr_paths.4.d` | вручну | Las deudas del pueblo están pagadas y los hombres que las pagaron ocupan ahora un puesto en el ayuntamiento, q… |
| 0.835 | german | [replace/RIP_shared_church_content_l_german.yml:104](../localisation/replace/RIP_shared_church_content_l_german.yml#L104) `rip_faith_disaster.8.d` | вручну | Ein Besucher kam mit Briefen, Interesse an unseren Seminaren und einer Liste mit Fragen zum Kalender. Er ist h… |
| 0.846 | spanish | [replace/RIP_ZAZ_content_l_spanish.yml:337](../localisation/replace/RIP_ZAZ_content_l_spanish.yml#L337) `zaz_10_desc` | вручну | Severyn Nalyvaiko, antiguo miembro de nuestro servicio, ha enviado una lista de exigencias a la Szlachta en re… |
| 0.851 | german | [replace/RIP_ZAZ_content_l_german.yml:337](../localisation/replace/RIP_ZAZ_content_l_german.yml#L337) `zaz_10_desc` | вручну | Severyn Nalyvaiko, ein ehemaliges Mitglied unseres Dienstes, hat eine Liste mit Forderungen an die Szlachta hi… |
| 0.852 | english | [RIP_QAS_realm_l_english.yml:3](../localisation/RIP_QAS_realm_l_english.yml#L3) `qasim_khanate.1.d` | вручну | Following our recent conflicts with Kazan, Qasim, a prince of the Kazani royal house, has fled to our court se… |
| 0.854 | spanish | [replace/RIP_shared_steppe_content_l_spanish.yml:302](../localisation/replace/RIP_shared_steppe_content_l_spanish.yml#L302) `steppe_raid.10.d` | вручну | Durante generaciones, nuestras zonas fronterizas del sur han sufrido devastadoras incursiones de los tártaros … |
| 0.857 | spanish | [replace/RIP_shared_commonwealth_content_l_spanish.yml:259](../localisation/replace/RIP_shared_commonwealth_content_l_spanish.yml#L259) `plc_patrons.2.d` | вручну | La viuda de un príncipe de Volinia, ortodoxa al igual que los antepasados de su marido, ha legado sus propieda… |
| 0.860 | spanish | [replace/RIP_CHR_content_l_spanish.yml:661](../localisation/replace/RIP_CHR_content_l_spanish.yml#L661) `chr_proclaim_great_chernihiv_desc` | вручну | Chernihivo, Nóvgorod-Siverskyi, Starodub, Rylsk, Briansk y Kursk vuelven a depender de una misma cancillería, … |
| 0.866 | english | [RIP_ZAZ_realm_l_english.yml:475](../localisation/RIP_ZAZ_realm_l_english.yml#L475) `zaz_21_desc` | вручну | We stormed the tabor, and our army slaughtered everyone related to the Cossacks, including their families. Onl… |
| 0.867 | french | [replace/RIP_shared_belarus_content_l_french.yml:145](../localisation/replace/RIP_shared_belarus_content_l_french.yml#L145) `polesian_belarus.3.d` | вручну | Sur les terres de Polotsk, Minsk, Turov et Vitebsk, un sentiment commun se développe : nous sommes un seul peu… |
| 0.870 | spanish | [replace/RIP_shared_west_ruthenian_content_l_spanish.yml:46](../localisation/replace/RIP_shared_west_ruthenian_content_l_spanish.yml#L46) `svydrigaylo.001.d` | вручну | El Consejo de Starshyna ha declarado oficialmente la independencia de la Confederación de Rutenia. Este anunci… |
| 0.871 | german | [RIP_TUR_danube_campaigns_l_german.yml:3](../localisation/RIP_TUR_danube_campaigns_l_german.yml#L3) `rip_tur_danube.1.d` і ще 5 | вручну | Die ungarische Krone hält noch immer den Donauübergang. Die Pforte kann ihren Vorstoß ins Karpatenbecken erneu… |
| 0.871 | spanish | [replace/RIP_MOS_RUS_content_l_spanish.yml:186](../localisation/replace/RIP_MOS_RUS_content_l_spanish.yml#L186) `troubles.1.d` | генератор | Un joven que se encuentra en la casa de un magnate en Sambir afirma ser el hijo del antiguo zar, y los miembro… |
| 0.872 | french | [replace/RIP_ZAZ_content_l_french.yml:163](../localisation/replace/RIP_ZAZ_content_l_french.yml#L163) `desc_zaz_turkish_help` | вручну | Les cosaques zaporogues ont cruellement besoin de l’aide de l’Empire ottoman. Nos ennemis sont nombreux et pui… |
| 0.873 | french | [replace/RIP_ZAZ_content_l_french.yml:353](../localisation/replace/RIP_ZAZ_content_l_french.yml#L353) `zaz_14_desc` | вручну | En acceptant l'offre de paix, nous avons mis fin au soulèvement. Les villes capturées nous furent cédées et le… |
| 0.874 | spanish | [replace/RIP_HET_content_l_spanish.yml:756](../localisation/replace/RIP_HET_content_l_spanish.yml#L756) `HET_the_kish_the_sich_rada_and_military_court_desc` | вручну | El Kish, o Ejército de Zaporozhia, y la Rada de Sich no solo gobiernan el Hetmanato, sino que también constitu… |
| 0.875 | french | [replace/RIP_KIE_content_l_french.yml:103](../localisation/replace/RIP_KIE_content_l_french.yml#L103) `KIE_dniestr_trade_route_desc` | вручну | Les céréales, le sel, la cire et les tissus parcourent la route qui relie Cracovie à Kyiv et aux ports de la m… |
| 0.877 | english | [RIP_ZAZ_realm_l_english.yml:432](../localisation/RIP_ZAZ_realm_l_english.yml#L432) `zaz_10_desc` | вручну | Severyn Nalyvaiko, a former member of our service, has sent a list of demands to the Szlachta regarding the up… |
| 0.878 | spanish | [replace/RIP_shared_church_content_l_spanish.yml:96](../localisation/replace/RIP_shared_church_content_l_spanish.yml#L96) `rip_faith_disaster.6.d` | вручну | Los hombres que firmaron en Brest han fallecido, al igual que los que se negaron a hacerlo. Lo que queda es un… |
| 0.880 | spanish | [replace/RIP_KIE_content_l_spanish.yml:294](../localisation/replace/RIP_KIE_content_l_spanish.yml#L294) `kyiv_succession_history.1.d` | вручну | Casimiro ha devuelto a Kyiv un príncipe de su propia estirpe, y nadie en la corte ha dejado por escrito si el … |
| 0.882 | spanish | [replace/RIP_KRU_government_rada_l_spanish.yml:10](../localisation/replace/RIP_KRU_government_rada_l_spanish.yml#L10) `kru_rada_starshyna_desc` | генератор | Los oficiales cosacos tienen la palabra en la Rada. Su orden del día -los nombramientos en los regimientos, el… |
| 0.883 | spanish | [replace/RIP_shared_steppe_content_l_spanish.yml:325](../localisation/replace/RIP_shared_steppe_content_l_spanish.yml#L325) `steppe_raid.7.d` | вручну | La catástrofe se ha abatido sobre nuestras zonas fronterizas, ya que los cosacos de se adentraron profundament… |
| 0.884 | french | [replace/RIP_HET_content_l_french.yml:397](../localisation/replace/RIP_HET_content_l_french.yml#L397) `het_flavor.7.d` | вручну | Hetman L'alliance de Mazepa avec la Suède contre la Russie s'est soldée par une défaite catastrophique à Polta… |
| 0.884 | spanish | [replace/RIP_shared_frontier_border_watch_l_spanish.yml:9](../localisation/replace/RIP_shared_frontier_border_watch_l_spanish.yml#L9) `uzh_carpathian_captaincy_reform_desc` | генератор | Los capitanes de los castillos controlan los pasos fronterizos, los puestos aduaneros y la ruta de la sal de l… |
| 0.884 | spanish | [replace/RIP_shared_steppe_content_l_spanish.yml:166](../localisation/replace/RIP_shared_steppe_content_l_spanish.yml#L166) `raid_mechanics.22.d` і ще 5 | вручну | Nuestra incursión tuvo un éxito moderado, ya que nos permitió traer de vuelta algo de botín y ganado. Aunque n… |
| 0.885 | spanish | [replace/RIP_ZAZ_content_l_spanish.yml:379](../localisation/replace/RIP_ZAZ_content_l_spanish.yml#L379) `zaz_21_desc` | вручну | Asaltamos el campamento y nuestro ejército masacró a todos los vinculados a los cosacos, incluidas sus familia… |
| 0.885 | spanish | [replace/RIP_shared_greek_catholic_content_l_spanish.yml:370](../localisation/replace/RIP_shared_greek_catholic_content_l_spanish.yml#L370) `uniate_crown.3.d` | вручну | Se entera por un empleado de la cancillería, una mañana cualquiera, a través de una copia elaborada para el ar… |
| 0.887 | english | [RIP_QAS_realm_l_english.yml:24](../localisation/RIP_QAS_realm_l_english.yml#L24) `qasim_khanate.5.d` | вручну | A group of Tatars, fleeing conflicts in the eastern steppes, have petitioned for permission to settle in our e… |
| 0.889 | spanish | [replace/RIP_CHR_content_l_spanish.yml:638](../localisation/replace/RIP_CHR_content_l_spanish.yml#L638) `chr_paths.7.d` | вручну | El examen de la cancillería se celebró en el refectorio, en latín, rutenio y polaco, y la lista de los aprobad… |
| 0.890 | spanish | [replace/RIP_shared_cossack_content_l_spanish.yml:89](../localisation/replace/RIP_shared_cossack_content_l_spanish.yml#L89) `form_cossack_host_desc` | вручну | El Ejército debe ser capaz de mantener una línea a pie, protegerla con jinetes y, una vez que se disponga de a… |
| 0.890 | spanish | [replace/RIP_shared_commonwealth_content_l_spanish.yml:215](../localisation/replace/RIP_shared_commonwealth_content_l_spanish.yml#L215) `plc_confederation_of_bar_desc` | вручну | La nobleza de las zonas fronterizas se ha confederado en Bar para oponerse al acuerdo impuesto a la Dieta. Los… |
| 0.890 | spanish | [replace/RIP_MOS_RUS_content_l_spanish.yml:162](../localisation/replace/RIP_MOS_RUS_content_l_spanish.yml#L162) `russian_orthodox.8.d` | генератор | Muchas tierras que en su día formaron parte de la Rus siguen estando en manos de príncipes menores o de otras … |
| 0.891 | english | [RIP_shared_church_affairs_l_english.yml:83](../localisation/RIP_shared_church_affairs_l_english.yml#L83) `rip_faith_disaster.6.d` | вручну | The men who signed at Brest are dead and so are the men who refused. What is left is a generation baptised int… |
| 0.891 | spanish | [replace/RIP_shared_greek_catholic_content_l_spanish.yml:245](../localisation/replace/RIP_shared_greek_catholic_content_l_spanish.yml#L245) `rip_privilege_eastern_rite_eparchies_desc` | вручну | La Corona mantiene a los obispos de rito bizantino y a sus parroquias tal y como están, bajo la autoridad de R… |
| 0.894 | english | [RIP_shared_belarus_affairs_l_english.yml:134](../localisation/RIP_shared_belarus_affairs_l_english.yml#L134) `polesian_belarus.6.d` і ще 8 | вручну | Vitebsk commands the strategic Western Dvina trade route connecting us to Riga and the Baltic Sea. By expandin… |
| 0.894 | spanish | [replace/RIP_shared_commonwealth_content_l_spanish.yml:286](../localisation/replace/RIP_shared_commonwealth_content_l_spanish.yml#L286) `plc_zadnieprze.2.d` | вручну | Cinco años después, las ciudades del príncipe se alzan a orillas del Sula y del Psel, al igual que los atrasos… |
| 0.895 | spanish | [replace/RIP_KIE_kyiv_names_l_spanish.yml:47](../localisation/replace/RIP_KIE_kyiv_names_l_spanish.yml#L47) `rus_the_empire_of_russia_desc` і ще 5 | вручну | El de heredó cargos y obligaciones de la Rus de Kyiv. Para ser escuchados entre las grandes potencias de Europ… |
| 0.897 | spanish | [replace/RIP_UZH_content_l_spanish.yml:584](../localisation/replace/RIP_UZH_content_l_spanish.yml#L584) `UZH_palatial_reform_reward_tt` | вручну | Pone en marcha de inmediato la reforma del gobierno palatino de nivel 10 , acorde con nuestra línea política e… |
| 0.898 | english | [RIP_shared_frontier_lordships_l_english.yml:30](../localisation/RIP_shared_frontier_lordships_l_english.yml#L30) `border_principalities.2.d` | вручну | The Glinski family claims descent from the mighty Mamai, the Mongol general who once dominated the steppes. Th… |
| 0.898 | spanish | [replace/RIP_ZAZ_content_l_spanish.yml:1112](../localisation/replace/RIP_ZAZ_content_l_spanish.yml#L1112) `zaz_sacred_horde_reform_desc` | вручну | El Ejército se mantiene a la cabeza y se adentra en la estepa según las reglas de la estepa: un campamento que… |
| 0.900 | spanish | [replace/RIP_HET_content_l_spanish.yml:353](../localisation/replace/RIP_HET_content_l_spanish.yml#L353) `het_flavor.1.d` | вручну | Hay que cubrir el cargo de hetman, el líder elegido del Hetmanato cosaco. Los starshyna (oficiales) y los coro… |
| 0.901 | spanish | [replace/RIP_shared_greek_catholic_content_l_spanish.yml:125](../localisation/replace/RIP_shared_greek_catholic_content_l_spanish.yml#L125) `dniester_estuary.20.d` і ще 6 | вручну | El comercio del vino a lo largo del estuario del Dniéster está en pleno auge, ya que los comerciantes griegos … |
| 0.904 | spanish | [RIP_shared_ruthenian_legacy_missions_l_spanish.yml:71](../localisation/RIP_shared_ruthenian_legacy_missions_l_spanish.yml#L71) `ukr_ruthenian_empire_desc` і ще 9 | генератор | Llevemos a buen término nuestras grandes empresas y establezcamos un Estado imperial estable y prestigioso. Fo… |
| 0.906 | spanish | [replace/RIP_shared_steppe_content_l_spanish.yml:141](../localisation/replace/RIP_shared_steppe_content_l_spanish.yml#L141) `raid_mechanics.10.c` і ще 10 | вручну | Recorre las carreteras de la estepa en busca de yasyr y rebaños Despide a los jinetes y mándalos a casa Nuestr… |
| 0.909 | french | [replace/RIP_ZAZ_content_l_french.yml:932](../localisation/replace/RIP_ZAZ_content_l_french.yml#L932) `ZAZ_only_zaz_desc` і ще 4 | вручну | Nul roi, tsar, sultan ni khan ne détient notre charte. Si la Rada choisit de faire cavalier seul, elle devra é… |
| 0.910 | french | [replace/RIP_shared_commonwealth_content_l_french.yml:158](../localisation/replace/RIP_shared_commonwealth_content_l_french.yml#L158) `POL_not_triatomic_federation_tt` і ще 12 | вручну | L' Union des trois nations reste à établir avec un partenaire ruthène maintenu. N'a pas de sujet de type Princ… |
| 0.913 | spanish | [replace/RIP_PDL_content_l_spanish.yml:13](../localisation/replace/RIP_PDL_content_l_spanish.yml#L13) `desc_pdl_cossack_integration` і ще 11 | вручну | Los guerreros cosacos se han integrado en nuestra estructura militar, aportando su experiencia en caballería y… |
| 0.913 | spanish | [replace/RIP_shared_steppe_content_l_spanish.yml:83](../localisation/replace/RIP_shared_steppe_content_l_spanish.yml#L83) `desc_rip_raid_threat_medium` і ще 10 | вручну | Los jinetes conocen nuestras carreteras y los pueblos que las bordean. La siguiente incursión en una provincia… |
| 0.916 | spanish | [replace/RIP_HET_content_l_spanish.yml:345](../localisation/replace/RIP_HET_content_l_spanish.yml#L345) `HET_exiles_and_freedom_seekers_desc` і ще 5 | вручну | Nuestra ubicación entre el Imperio, Moscovia y la Sublime Puerta atrae a exiliados de todas las fronteras. Pod… |
| 0.919 | spanish | [replace/RIP_shared_orthodox_content_l_spanish.yml:82](../localisation/replace/RIP_shared_orthodox_content_l_spanish.yml#L82) `orthodox_crusade.20.d` і ще 8 | вручну | Nuestra cruzada ha unido a los cristianos ortodoxos de todo el mundo. Naciones que antes se miraban con recelo… |
| 0.921 | english | [RIP_ZAZ_realm_l_english.yml:106](../localisation/RIP_ZAZ_realm_l_english.yml#L106) `ZAZ_GOL_tribes_4_desc` і ще 7 | вручну | Tribute of the Mountains: With most of the Caucasus already sworn to the Host, the remaining mountain lords co… |
| 0.922 | spanish | [replace/RIP_HET_content_l_spanish.yml:110](../localisation/replace/RIP_HET_content_l_spanish.yml#L110) `desc_het_swedish_gambit` і ще 8 | вручну | Hemos unido nuestras fuerzas a las de Suecia contra Rusia, apostándolo todo a la posibilidad de que los ejérci… |
| 0.924 | spanish | [replace/RIP_VOL_content_l_spanish.yml:436](../localisation/replace/RIP_VOL_content_l_spanish.yml#L436) `vol_path_events.1.d` і ще 5 | вручну | Los enviados nos instan a buscar aliados en el extranjero. Los estamentos, en cambio, quieren que resolvamos p… |
| 0.925 | spanish | [replace/RIP_shared_ruthenian_content_l_spanish.yml:184](../localisation/replace/RIP_shared_ruthenian_content_l_spanish.yml#L184) `khmelnytsky_events.8.d` і ще 8 | вручну | Las cofradías han abierto sus salas a los vecinos del pueblo. Sus ancianos recogen limosnas y llevan peticione… |
| 0.926 | spanish | [replace/RIP_QAS_content_l_spanish.yml:4](../localisation/replace/RIP_QAS_content_l_spanish.yml#L4) `conquered_khanate_desc` і ще 17 | вручну | La reciente conquista de este kanato ha provocado un gran malestar entre la población local. La conquista ha i… |

Показано 60 з 72. Повний список разом із шаблонними рядками: `diagnostics/ai_style_audit/flagged_qwen25-3b-4bit.csv`.

## Документи

Перевірено фрагментів: 1701 з 1701, слів: 162363. Код, таблиці, заголовки й переліки без українського тексту не оцінюються. Людського зразка українською немає, тому немає й межі та висновку: нижче лише фрагменти з найнижчими оцінками.

| Оцінка | Місце | Початок тексту |
|---:|---|---|
| 0.828 | [KYIV_DNIEPER_HISTORICAL_PROCESSES.md:40](../docs/KYIV_DNIEPER_HISTORICAL_PROCESSES.md#L40) | Ця система відтворює ключові історичні процеси Київщини та Наддніпрянщини від 1444 до 1821 року. Система місти… |
| 0.862 | [GOVERNMENT_STATUS_UI.uk.md:29](../docs/GOVERNMENT_STATUS_UI.uk.md#L29) | Частки розвитку культури, відмінної від основної, та неприйнятого розвитку беруться з чинного щомісячного пере… |
| 0.869 | [SLOBODA_REGIMENT_CORES_MAP.uk.md:228](../docs/SLOBODA_REGIMENT_CORES_MAP.uk.md#L228) | Вибірка сотенних міст, для яких є координати в API Вікіпедії, за переліками з української Вікіпедії (розд. 8).… |
| 0.873 | [RUSSIAN_ORTHODOX_README.md:41](../docs/RUSSIAN_ORTHODOX_README.md#L41) | Витрачається на аспекти та благословення Додаткова генерація від завоювань і навернень Умова: Власник Москви, … |
| 0.873 | [CHR_VLN_CAMPAIGNS_20261213.uk.md:71](../docs/CHR_VLN_CAMPAIGNS_20261213.uk.md#L71) | У закладках 1569 року Луцьк, Рівне й Кременець зберігають попередню релігію при переході під владу Корони. Рег… |
| 0.875 | [RUSSIAN_ORTHODOX_README.md:188](../docs/RUSSIAN_ORTHODOX_README.md#L188) | Ефект: Конверсія в російську культуру, короткотривалі бонуси is_russian_orthodox_nation - Перевірка релігії ca… |
| 0.879 | [ORTHODOX_CRUSADE_SYSTEM.md:222](../docs/ORTHODOX_CRUSADE_SYSTEM.md#L222) | Єрусалим важчий. Вищі вимоги відповідають складності. Кращі нагороди виправдовують виклик. Подумайте, чи не вз… |
| 0.879 | [CHR_VLN_CAMPAIGNS_20261213.uk.md:89](../docs/CHR_VLN_CAMPAIGNS_20261213.uk.md#L89) | Міська хартія, від 1623 року. Християнський власник за миру та контролю національного Чернігова може підтверди… |
| 0.879 | [PROVINCE_NAMES_NORMALIZATION_NOTES.md:84](../docs/PROVINCE_NAMES_NORMALIZATION_NOTES.md#L84) | Причина: вони суперечать чинній моделі назв і змінили б те, що бачить гравець. У кожному записі — збережене чи… |
| 0.882 | [VOLHYNIA_MISSION_REWORK.uk.md:285](../docs/VOLHYNIA_MISSION_REWORK.uk.md#L285) | Події rip_galicia.2 і rip_galicia.3 читають west_ukraine_hlc_heritage_missions, а синод не вимагає галицького … |
| 0.887 | [CHR_VLN_CAMPAIGNS_20261213.uk.md:70](../docs/CHR_VLN_CAMPAIGNS_20261213.uk.md#L70) | У 1452–1464 роках незалежна Волинь із національним Луцьком може отримати пропозицію литовської зверхності за м… |
| 0.887 | [BORDER_PRINCIPALITIES_SYSTEM.md:116](../docs/BORDER_PRINCIPALITIES_SYSTEM.md#L116) | Заснування: 1452 Засновник: Qasim, son of Kazan Khan Призначення: московська маріонеткова держава, щоб тримати… |
| 0.888 | [RUSSIAN_ORTHODOX_IMPLEMENTATION.md:204](../docs/RUSSIAN_ORTHODOX_IMPLEMENTATION.md#L204) | russian_orthodox.10: взяття Константинополя (зміна власника провінції 151) russian_orthodox.11: імперська церк… |
| 0.893 | [RUNTIME_SCOPE_TRIAGE_20261015.uk.md:84](../docs/RUNTIME_SCOPE_TRIAGE_20261015.uk.md#L84) | Окремий контрольний прогін відтворює кожну фазу з копії того самого сейва. Після завантаження зафіксувати пози… |
| 0.895 | [RO_COMMUNION_REVISION_20261010.uk.md:228](../docs/RO_COMMUNION_REVISION_20261010.uk.md#L228) | rip_ro_reform_desire — окремий московський показник у відсотках, а не Патріарший авторитет чи Fervor. Його одн… |
