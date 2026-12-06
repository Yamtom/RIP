# Розподіл і оцінка коментарів та документів RIP

Створено: 6 грудня 2026 · генератор `tools/rate_docs.py`, коментарі — `tools/export_mod_comments.py`.

## Як читати оцінки

Шкала 1–12: **В** — відповідність коду й іншим документам, **Д** — доречність (чи потрібен і чи на нього посилаються), **Р** — стан реалізації описаного. Оцінки **евристичні**: беруть звʼязок із тестами, кількість посилань, свіжість, маркери «виправлено/відкрито/застаріло»; вміст кожного з 136 документів вручну не перечитувався. Оцінки 1–4 і 11–12 варто перевіряти людиною.

## Підсумок за категоріями

| Категорія | Документів | В | Д | Р |
|---|---|---|---|---|
| ознайомчі | 24 | 8.1 | 7.9 | 7.1 |
| технічні | 33 | 8.0 | 7.6 | 7.0 |
| дизайнерські | 79 | 8.3 | 8.0 | 7.3 |

## Документи: ознайомчі

| Файл | Рядків | Змінено | В | Д | Р |
|---|---|---|---|---|---|
| `AUTHENTICITY_IMPLEMENTATION_137.uk.md` | 104 | 2026-11-18 | 9 | 8 | 8 |
| `CHERNIHIV_HISTORICAL_PROCESSES.md` | 162 | 2026-11-18 | 8 | 6 | 8 |
| `CHERNIHIV_PATHS.md` | 173 | 2026-08-24 | 6 | 7 | 6 |
| `EPARCHY_TIMELINE.uk.md` | 280 | 2026-11-18 | 8 | 9 | 6 |
| `GREEK_CATHOLIC_WINDOW_GUIDE.uk.md` | 259 | 2026-11-26 | 10 | 11 | 7 |
| `HANDOFF.md` | 2496 | 2026-12-06 | 9 | 11 | 6 |
| `KYIV_DNIEPER_HISTORICAL_PROCESSES.md` | 419 | 2026-11-18 | 8 | 6 | 8 |
| `KYIV_MISSION_HISTORICAL_CONTEXT.uk.md` | 55 | 2026-11-25 | 9 | 8 | 7 |
| `OLD_MOD_INTEGRATION.md` | 195 | 2026-11-18 | 8 | 6 | 8 |
| `PRIVILEGE_ART_HANDOFF_20261112.uk.md` | 28 | 2026-11-15 | 8 | 5 | 7 |
| `PROVINCE_NAMES.md` | 167 | 2026-11-15 | 8 | 7 | 8 |
| `PROVINCE_NAMES_NORMALIZATION_NOTES.md` | 171 | 2026-09-02 | 6 | 7 | 7 |
| `RELIGION_MECHANICS_ATLAS.uk.md` | 540 | 2026-10-27 | 8 | 8 | 5 |
| `RUSSIAN_ORTHODOX_IMPLEMENTATION.md` | 647 | 2026-11-18 | 8 | 8 | 8 |
| `RUSSIAN_ORTHODOX_QUICKREF.md` | 356 | 2026-10-15 | 7 | 8 | 7 |
| `RUSSIAN_ORTHODOX_README.md` | 342 | 2026-11-18 | 7 | 8 | 7 |
| `SLOBOZHANSHCHYNA_HISTORICAL_PROCESSES.md` | 374 | 2026-08-18 | 6 | 7 | 7 |
| `STYLE_GLOSSARY.md` | 431 | 2026-11-29 | 10 | 11 | 8 |
| `VOLHYNIA_AUSTRIAN_POLISH_PATHS.md` | 451 | 2026-11-25 | 9 | 8 | 7 |
| `VOL_PATHS_QUICKREF.md` | 117 | 2026-11-20 | 8 | 7 | 7 |
| `WEST_UKRAINE_HISTORY.md` | 704 | 2026-11-18 | 8 | 8 | 8 |
| `WORKSHOP_LISTING.md` | 189 | 2026-10-27 | 8 | 8 | 6 |
| `ZAPORIZHIA_PATHS.md` | 136 | 2026-11-21 | 9 | 8 | 8 |
| `core_ruthenia_visual_prompts.md` | 189 | 2026-11-15 | 9 | 10 | 7 |

## Документи: технічні

| Файл | Рядків | Змінено | В | Д | Р |
|---|---|---|---|---|---|
| `ADVISOR_HISTORY_AUDIT.uk.md` | 334 | 2026-11-16 | 9 | 7 | 6 |
| `ADVISOR_VANILLA_COMPARISON.md` | 196 | 2026-11-16 | 8 | 7 | 7 |
| `CANONICAL_ROOT_MIGRATION.md` | 56 | 2026-08-18 | 6 | 8 | 7 |
| `CHURCH_BALANCE_PROTOCOL.uk.md` | 124 | 2026-09-29 | 6 | 9 | 7 |
| `CHURCH_GUI_LAYOUT_STATUS.uk.md` | 305 | 2026-10-19 | 8 | 8 | 6 |
| `CHURCH_LOAD_CRASH_20260912.uk.md` | 39 | 2026-09-12 | 6 | 7 | 6 |
| `CHURCH_REDESIGN_VERIFICATION.uk.md` | 223 | 2026-09-29 | 6 | 9 | 8 |
| `CHURCH_SCRIPT_ERRORS_20261019.uk.md` | 217 | 2026-10-27 | 8 | 9 | 5 |
| `COUNTRY_HISTORY_AUDIT.uk.md` | 169 | 2026-11-25 | 9 | 7 | 7 |
| `COUNTRY_VANILLA_COMPARISON.md` | 3236 | 2026-11-25 | 9 | 8 | 7 |
| `DECISION_AUDIT_137.uk.md` | 2456 | 2026-11-25 | 9 | 7 | 7 |
| `DIPLOMACY_HISTORY_AUDIT.uk.md` | 224 | 2026-11-16 | 8 | 6 | 8 |
| `DIPLOMACY_VANILLA_COMPARISON.md` | 151 | 2026-11-16 | 8 | 7 | 7 |
| `EU4_MOD_AUDITOR_SKILL_IMPORT.uk.md` | 70 | 2026-08-23 | 6 | 6 | 7 |
| `EVENTS_LAYOUT_AUDIT_20261027.uk.md` | 181 | 2026-11-26 | 9 | 10 | 8 |
| `EVENT_CHAINS_AUDIT_2026-02-28.md` | 112 | 2026-10-27 | 8 | 7 | 8 |
| `GOVERNMENT_AUDIT_20261017.uk.md` | 816 | 2026-11-18 | 8 | 7 | 7 |
| `GOVERNMENT_MECHANICS_AUDIT_20261017.uk.md` | 169 | 2026-11-18 | 8 | 6 | 7 |
| `GREEK_CATHOLIC_MANUAL_QA.uk.md` | 287 | 2026-11-28 | 10 | 9 | 6 |
| `HIDDEN_EVENT_SHAPE.uk.md` | 133 | 2026-10-27 | 9 | 9 | 8 |
| `INTERFACE_TECHNICAL_DESIGN.uk.md` | 129 | 2026-12-04 | 10 | 10 | 6 |
| `LIVE_QA_CHECKLIST_20261206.uk.md` | 70 | 2026-12-06 | 9 | 8 | 5 |
| `LOCALISATION_REPLACE_LAYOUT.uk.md` | 54 | 2026-11-28 | 9 | 7 | 8 |
| `ORPHAN_EVENTS_REVIEW_20261128.uk.md` | 319 | 2026-11-28 | 9 | 9 | 8 |
| `PROVINCE_HISTORY_AUDIT.uk.md` | 202 | 2026-11-16 | 7 | 6 | 8 |
| `PROVINCE_VANILLA_COMPARISON.md` | 3921 | 2026-11-16 | 9 | 8 | 7 |
| `REGIONAL_REFORM_AUDIT.uk.md` | 86 | 2026-10-18 | 9 | 8 | 6 |
| `RELIGION_SETTLEMENT_VERIFICATION.uk.md` | 89 | 2026-09-29 | 6 | 8 | 7 |
| `RUNTIME_SCOPE_TRIAGE_20261015.uk.md` | 67 | 2026-10-15 | 7 | 6 | 7 |
| `RUTHENIANEW_EXTRACTION_AUDIT.md` | 52 | 2026-11-18 | 7 | 6 | 8 |
| `WAR_HISTORY_AUDIT.uk.md` | 33 | 2026-11-16 | 8 | 8 | 8 |
| `WAR_VANILLA_COMPARISON.md` | 1137 | 2026-11-16 | 8 | 7 | 7 |
| `core_ruthenia_visual_audit.md` | 72 | 2026-11-18 | 9 | 8 | 7 |

## Документи: дизайнерські

| Файл | Рядків | Змінено | В | Д | Р |
|---|---|---|---|---|---|
| `ALTERNATIVE_HISTORY_LABELS_20261021.uk.md` | 98 | 2026-11-25 | 9 | 8 | 7 |
| `ARCHITECTURE_UX_ART_REVIEW_20261129.uk.md` | 157 | 2026-12-06 | 8 | 7 | 7 |
| `BALANCE_PLAYTEST_REPORT.md` | 327 | 2026-12-06 | 10 | 11 | 8 |
| `BELARUS_POLESIA_MISSIONS_DESIGN_20261128.uk.md` | 748 | 2026-11-28 | 9 | 7 | 8 |
| `BORDER_MECHANICS_20261019.uk.md` | 299 | 2026-11-27 | 9 | 10 | 8 |
| `BORDER_PRINCIPALITIES_SYSTEM.md` | 468 | 2026-11-18 | 9 | 9 | 7 |
| `CESARSTVO_INTEGRATION.uk.md` | 98 | 2026-10-17 | 8 | 8 | 7 |
| `CHERNIHIV_MISSIONS_REVIEW_20261121.uk.md` | 83 | 2026-11-22 | 8 | 7 | 8 |
| `CHURCH_BANNER_PROMPTS.md` | 29 | 2026-10-15 | 8 | 7 | 7 |
| `CHURCH_BANNER_UI.uk.md` | 31 | 2026-10-15 | 8 | 7 | 7 |
| `CHURCH_GOVERNANCE_20261015.uk.md` | 107 | 2026-10-15 | 8 | 7 | 8 |
| `CHURCH_REDESIGN_20260911.uk.md` | 471 | 2026-10-10 | 9 | 10 | 7 |
| `CULTURAL_AUTHENTICITY_130.uk.md` | 180 | 2026-09-09 | 6 | 8 | 8 |
| `CULTURE_REDESIGN_PROPOSAL.uk.md` | 291 | 2026-10-27 | 8 | 6 | 7 |
| `DESIGN_DECISIONS_AND_RUNTIME_QA_20261021.uk.md` | 236 | 2026-10-22 | 8 | 7 | 7 |
| `DIOCESAN_UNION.uk.md` | 187 | 2026-11-18 | 8 | 8 | 6 |
| `DNIESTER_DECISION_LIFECYCLE_20261021.uk.md` | 98 | 2026-10-27 | 8 | 6 | 8 |
| `EU4_GOVERNMENT_MECHANICS_UI_STYLE.uk.md` | 440 | 2026-11-15 | 8 | 7 | 8 |
| `EVENT_CHAIN_FIXES_20261027.uk.md` | 23 | 2026-11-11 | 8 | 7 | 6 |
| `FAITH_MECHANICS_REWORK.md` | 326 | 2026-11-28 | 8 | 9 | 8 |
| `GAMEDESIGN_ANALYSIS_20261125.uk.md` | 439 | 2026-11-27 | 8 | 8 | 7 |
| `GAME_DESIGN_DOCUMENT.uk.md` | 568 | 2026-12-06 | 9 | 11 | 8 |
| `GAME_DESIGN_REVIEW_20261125.uk.md` | 72 | 2026-11-25 | 9 | 9 | 8 |
| `GC_ICON_AI.uk.md` | 48 | 2026-11-26 | 8 | 9 | 8 |
| `GC_SYNOD_CONSEQUENCES.uk.md` | 55 | 2026-11-26 | 8 | 9 | 8 |
| `GFX_INTERFACE_VISION.uk.md` | 277 | 2026-12-06 | 9 | 9 | 6 |
| `GOVERNMENT_AUTHENTICITY_105.uk.md` | 395 | 2026-12-05 | 10 | 11 | 8 |
| `GOVERNMENT_COUNCIL_FIXES_20261017.uk.md` | 22 | 2026-10-17 | 8 | 5 | 7 |
| `GOVERNMENT_REDESIGN_PROPOSAL.uk.md` | 427 | 2026-10-27 | 8 | 8 | 8 |
| `GOVERNMENT_REFORMS_MAP.uk.md` | 675 | 2026-12-05 | 10 | 11 | 7 |
| `GOVERNMENT_STATUS_REDESIGN.uk.md` | 109 | 2026-11-21 | 7 | 7 | 8 |
| `GOVERNMENT_STATUS_UI.uk.md` | 180 | 2026-12-05 | 9 | 9 | 7 |
| `GREEK_CATHOLIC_CURIA_BALANCE.uk.md` | 122 | 2026-11-26 | 9 | 9 | 7 |
| `GREEK_CATHOLIC_PRIVILEGES.uk.md` | 60 | 2026-10-02 | 8 | 7 | 6 |
| `GREEK_CATHOLIC_SYNOD_CONSEQUENCES.uk.md` | 162 | 2026-11-26 | 9 | 8 | 6 |
| `HABSBURG_GREEK_CATHOLIC_1771_1774.uk.md` | 60 | 2026-11-18 | 8 | 8 | 8 |
| `HET_METROPOLIA.uk.md` | 21 | 2026-10-29 | 8 | 5 | 7 |
| `HET_ZAZ_MISSIONS_20261122.uk.md` | 359 | 2026-11-25 | 9 | 8 | 7 |
| `HISTORICAL_RECORD_MISSIONS.uk.md` | 28 | 2026-11-25 | 9 | 6 | 7 |
| `INTERFACE_REVIEW.uk.md` | 72 | 2026-11-18 | 8 | 6 | 6 |
| `KRU_HET_DECISION_REPAIRS_20261021.uk.md` | 112 | 2026-10-21 | 8 | 8 | 7 |
| `KYIV_SUBJECT_FORMS.uk.md` | 58 | 2026-12-04 | 10 | 10 | 8 |
| `LITHUANIA_GRAND_DUCHY.md` | 187 | 2026-11-29 | 9 | 7 | 6 |
| `LIT_RECKONING_20261124.uk.md` | 72 | 2026-11-25 | 10 | 9 | 6 |
| `MAP_REWORK_SUGGESTIONS.md` | 654 | 2026-08-18 | 6 | 9 | 8 |
| `MISSIONS_VANILLA_SYNC_20261124.uk.md` | 62 | 2026-11-24 | 9 | 8 | 8 |
| `MISSION_TIES_20261124.uk.md` | 77 | 2026-11-25 | 9 | 10 | 8 |
| `NARRATIVE_AND_LOCALISATION_REVIEW_20261127.uk.md` | 135 | 2026-11-28 | 9 | 6 | 7 |
| `NARRATIVE_LOCALISATION_REVIEW_20261127.uk.md` | 206 | 2026-11-28 | 9 | 7 | 8 |
| `NOVGOROD_ZALESYE_MANSUR_JAGOLDAI_SYSTEM.md` | 85 | 2026-11-15 | 8 | 6 | 7 |
| `OLD_BELIEVERS_MODEL.uk.md` | 202 | 2026-10-29 | 7 | 8 | 6 |
| `OLD_BELIEVER_INSTITUTIONS.uk.md` | 148 | 2026-10-21 | 7 | 7 | 8 |
| `ORTHODOX_CRUSADE_SYSTEM.md` | 316 | 2026-11-18 | 8 | 7 | 8 |
| `PLC_RUTHENIAN_BRANCHES_20261124.uk.md` | 80 | 2026-11-27 | 9 | 8 | 6 |
| `PLT_POLOTSK_MISSIONS_20261124.uk.md` | 158 | 2026-11-25 | 8 | 9 | 7 |
| `POLISH_COMMONWEALTH_MISSIONS_20261123.uk.md` | 47 | 2026-11-25 | 9 | 8 | 7 |
| `RELIGION_CONTENT_REVIEW_20260907.uk.md` | 138 | 2026-09-12 | 6 | 9 | 8 |
| `RELIGION_REDESIGN_PROPOSAL.uk.md` | 289 | 2026-09-12 | 6 | 6 | 8 |
| `RELIGION_SETTLEMENT_20260911.uk.md` | 270 | 2026-09-29 | 6 | 9 | 8 |
| `RO_COMMUNION_REVISION_20261010.uk.md` | 250 | 2026-10-29 | 7 | 9 | 7 |
| `RO_FERVOR_CYCLE_20261010.uk.md` | 216 | 2026-10-27 | 8 | 9 | 8 |
| `RUSSIAN_ORTHODOX_BLESSING_WINDOW.uk.md` | 163 | 2026-10-23 | 8 | 7 | 8 |
| `RUSSIAN_ORTHODOX_REVIEW_20261010.uk.md` | 130 | 2026-10-11 | 7 | 8 | 7 |
| `RUSSIAN_ORTHODOX_TRADE_MISSIONS.md` | 79 | 2026-10-13 | 8 | 8 | 8 |
| `RUTHENIAN_CONTACT_MISSIONS_20261124.uk.md` | 67 | 2026-11-25 | 9 | 8 | 7 |
| `RUTHENIAN_GOVERNMENT_UI.uk.md` | 408 | 2026-11-24 | 9 | 10 | 8 |
| `RUTHENIAN_LEGACY_RESTORATION.uk.md` | 94 | 2026-11-21 | 8 | 7 | 8 |
| `RUTHENIAN_NAMESAKE_SEAT.uk.md` | 121 | 2026-12-04 | 9 | 9 | 8 |
| `RUTHENIAN_PARLIAMENT_NAMES.uk.md` | 264 | 2026-11-29 | 10 | 10 | 8 |
| `RUTHENIAN_PETITIONS.uk.md` | 21 | 2026-11-24 | 8 | 5 | 7 |
| `SLOBODA_REGIMENTS_CORES_REVIEW.uk.md` | 112 | 2026-10-17 | 8 | 8 | 8 |
| `SLOBODA_REGIMENT_CORES_MAP.uk.md` | 737 | 2026-11-15 | 7 | 8 | 7 |
| `SOVEREIGN_ACCORDS_AND_CAMPAIGN_BALANCE.uk.md` | 106 | 2026-12-06 | 9 | 8 | 7 |
| `STEPPE_RAIDING_SYSTEM.md` | 354 | 2026-11-28 | 10 | 11 | 6 |
| `UC_EDUCATION_AND_REMEMBRANCE.uk.md` | 43 | 2026-10-23 | 9 | 7 | 7 |
| `UZHHOROD_LOCAL_UNION.uk.md` | 278 | 2026-11-27 | 10 | 8 | 8 |
| `UZH_IDENTITY_REWARDS.uk.md` | 108 | 2026-11-19 | 8 | 6 | 6 |
| `VOLHYNIA_MISSION_REWORK.uk.md` | 345 | 2026-11-25 | 9 | 7 | 8 |
| `WEST_RUTHENIAN_CULTURAL_MANEUVER.uk.md` | 77 | 2026-11-18 | 8 | 6 | 7 |

## Коментарі у файлах мода

Усі коментарі (усе після `#`; у `.yml` — лише рядки, що починаються з `#`) виписані в
[`oktogrkomentari.txt`](../oktogrkomentari.txt), частина Б: 17 732 рядки з файлом, номером,
категорією й оцінками В/Д/Р. Частина А — 19 коментарів аудиту 29 листопада (було 7).

| Категорія | Коментарів | В | Д | Р |
|---|---|---|---|---|
| ознайомчі | 7 531 | 9,3 | 4,9 | 9,8 |
| технічні | 8 581 | 7,7 | 6,3 | 7,9 |
| дизайнерські | 1 620 | 9,1 | 7,4 | 10,0 |

Слабке місце — `missions/` (В 5,0 · Д 3,8 · Р 3,7): там багато закоментованого коду.
Оновити файл: `python -B tools/export_mod_comments.py`; перевірити актуальність: `--check`.
