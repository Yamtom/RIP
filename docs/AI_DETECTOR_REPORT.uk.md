# Звіт локального ШІ-детектора (Binoculars)

Пара моделей: `Qwen/Qwen2.5-3B` і `Qwen/Qwen2.5-3B-Instruct`, квантизація `4bit`. Поріг `0.9344` взято з калібрування на ванільній локалізації EU4. Оцінка нижча за поріг означає, що фрагмент статистично схожий на текст моделі. Це підказка, а не доказ: на коротких і сильно відредагованих текстах детектор помиляється.

Перевірено фрагментів: 883, пропущено коротких: 0, позначено: 27.

| Оцінка | Файл | Рядки | Ключі |
|---:|---|---|---|
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 2–21 | `rip_church_node_african_great_lakes_fund`, `rip_church_node_african_great_lakes_close`, `rip_church_node_kongo_fund` |
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 22–41 | `rip_church_node_ohio_fund`, `rip_church_node_ohio_close`, `rip_church_node_mexico_fund` |
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 42–61 | `rip_church_node_polynesia_node_fund`, `rip_church_node_polynesia_node_close`, `rip_church_node_australia_fund` |
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 62–81 | `rip_church_node_ganges_delta_fund`, `rip_church_node_ganges_delta_close`, `rip_church_node_doab_fund` |
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 82–101 | `rip_church_node_zanzibar_fund`, `rip_church_node_zanzibar_close`, `rip_church_node_cape_of_good_hope_fund` |
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 102–121 | `rip_church_node_kiev_fund`, `rip_church_node_kiev_close`, `rip_church_node_kazan_fund` |
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 122–141 | `rip_church_node_pest_fund`, `rip_church_node_pest_close`, `rip_church_node_krakow_fund` |
| 0.823 | `localisation/replace/RIP_shared_church_nodes_l_english.yml` | 142–161 | `rip_church_node_white_sea_fund`, `rip_church_node_white_sea_close`, `rip_church_node_north_sea_fund` |
| 0.842 | `localisation/RIP_shared_ruthenian_statehood_l_english.yml` | 9–14 | `rip_seat_become_chr_desc`, `rip_seat_become_zaz_title`, `rip_seat_become_zaz_desc` |
| 0.842 | `localisation/RIP_shared_ruthenian_statehood_l_english.yml` | 15–20 | `rip_seat_become_pdl_desc`, `rip_seat_become_uzh_title`, `rip_seat_become_uzh_desc` |
| 0.858 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 25–35 | `desc_rip_church_gc_east_pa_local_11`, `desc_rip_church_gc_east_pa_local_12`, `desc_rip_church_gc_east_pa_local_13` |
| 0.858 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 59–69 | `desc_rip_church_gc_middle_pa_local_17`, `desc_rip_church_gc_middle_pa_local_18`, `desc_rip_church_gc_middle_pa_local_19` |
| 0.858 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 81–91 | `desc_rip_church_gc_pa_country_17`, `desc_rip_church_gc_pa_country_18`, `desc_rip_church_gc_pa_country_19` |
| 0.858 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 103–113 | `desc_rip_church_gc_rome_pa_local_16`, `desc_rip_church_gc_rome_pa_local_17`, `desc_rip_church_gc_rome_pa_local_18` |
| 0.858 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 140–150 | `desc_rip_church_ro_pa_country_13`, `desc_rip_church_ro_pa_country_14`, `desc_rip_church_ro_pa_country_15` |
| 0.858 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 151–161 | `desc_rip_church_ro_pa_country_5`, `desc_rip_church_ro_pa_country_6`, `desc_rip_church_ro_pa_country_7` |
| 0.858 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 162–172 | `desc_rip_church_ro_pa_local_14`, `desc_rip_church_ro_pa_local_15`, `desc_rip_church_ro_pa_local_16` |
| 0.874 | `localisation/RIP_ZAZ_HET_missions_l_english.yml` | 408–425 | `rip_zaz_mtt_claim_sloboda_ukraine_smolensk_p`, `rip_zaz_mtt_claim_moldavia_podolia_volhynia_p`, `rip_zaz_mtt_claim_1943_2405_p` |
| 0.884 | `localisation/RIP_shared_ruthenian_statehood_l_english.yml` | 2–8 | `rip_seat_become_hlc_title`, `rip_seat_become_hlc_desc`, `rip_seat_become_vln_title` |
| 0.889 | `localisation/RIP_shared_ruthenian_statehood_l_english.yml` | 21–27 | `rip_seat_become_msk_desc`, `rip_seat_become_msl_title`, `rip_seat_become_msl_desc` |
| 0.905 | `localisation/RIP_ZAZ_realm_l_english.yml` | 731–748 | `zaz_flavor.14.d`, `zaz_flavor.14.a`, `zaz_flavor.14.b` |
| 0.909 | `localisation/RIP_shared_west_ruthenian_charters_l_english.yml` | 59–61 | `wr_cultural_maneuver.1.d`, `wr_cultural_maneuver.1.d_belarus`, `wr_cultural_maneuver.1.d_ruthenia` |
| 0.912 | `localisation/replace/RIP_shared_government_status_l_english.yml` | 815–825 | `rip_gov_rv_state_MunicipalCharters_mun0_l_tt`, `rip_gov_rv_state_MunicipalAccounts_mun0_l_tt`, `rip_gov_rv_state_ChanceryService_cha0_l_tt` |
| 0.913 | `localisation/RIP_shared_frontier_lordships_l_english.yml` | 26–39 | `border_principalities.1.a`, `border_principalities.1.b`, `border_principalities.2.t` |
| 0.926 | `localisation/replace/RIP_shared_church_redesign_l_english.yml` | 129–139 | `desc_rip_church_rite_favoured`, `desc_rip_church_rite_revoked`, `desc_rip_church_ro_high` |
| 0.927 | `localisation/replace/RIP_shared_government_status_l_english.yml` | 801–813 | `rip_gov_rv_state_ChanceryService_cha0_t_tt`, `rip_gov_rv_state_ChanceryRights_cha0_t_tt`, `rip_gov_rv_state_RegisterMuster_reg0_t_tt` |
| 0.934 | `localisation/RIP_shared_ruthenian_statehood_l_english.yml` | 252–297 | `adopt_the_trident_desc`, `proclaim_ruthenian_empire_title`, `proclaim_ruthenian_empire_desc` |
