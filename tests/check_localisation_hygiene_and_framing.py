"""Static contract for localisation hygiene, diegetic conditional framing, and fallback completeness."""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import localisation_replace_layout as layout  # noqa: E402

META_ALT_PATTERN = re.compile(
    r"alternate[\s-]+history|alternative[\s-]+history|counterfactual|\(Alt\.?\)|\[Alt\.?\]",
    re.I,
)
MANGLED_PATTERN = re.compile(r"\?[YGRBW!]|\?!|Krak\?w")
TYPO_SUFFIX_RE = re.compile(r"_(?:dec|des|dsc|titel|tilte|tite)$")
RUNTIME_MARKUP_RE = re.compile(r"\[[^\]]+\]|\$[^$\s]+\$|§.|£[A-Za-z0-9_]+£")
RETIRED_VISIBLE_TEXT = re.compile(
    r"\b(?:Kiev|Kiew|Kyiw|Baturin|ODS|Shogunate|Shogunat|Shogunado|"
    r"Internal maintenance event|map abstraction)\b", re.I,
)


def collect_catalogue(lang: str) -> tuple[dict[str, str], list[str]]:
    seen: dict[str, str] = {}
    dups: list[str] = []
    for yml in sorted((ROOT / "localisation").rglob(f"*_l_{lang}.yml")):
        for key, _, val in layout.parse_yml_entries(yml):
            if key in seen:
                dups.append(f"{lang}: duplicate key {key} in {yml.relative_to(ROOT).as_posix()}")
            seen[key] = val
    return seen, dups


def main() -> int:
    failures: list[str] = []
    en, en_dups = collect_catalogue("english")
    failures.extend(en_dups)

    assert "Levko" in en and "Levko." not in en, "Levko. typo returned in English loc"
    assert "ZAZ_RUS_threaten_tur_desc" in en and "ZAZ_RUS_threaten_tur_dec" not in en, "ZAZ_RUS_threaten_tur_dec typo returned"
    assert "desc_chr_cherhiniv_collegium" in en, "missing desc_chr_cherhiniv_collegium in English loc"

    # Narrative register and mechanics-in-tooltips regression guards
    bang_free_files = (
        "RIP_shared_steppe_raids_l_english.yml",
        "RIP_PDL_realm_l_english.yml",
        "RIP_shared_orthodox_crusades_l_english.yml",
        "RIP_VOL_realm_l_english.yml",
        "RIP_KIE_realm_l_english.yml",
        "RIP_KRU_realm_l_english.yml",
        "RIP_shared_frontier_estuary_l_english.yml",
    )
    for fname in bang_free_files:
        for key, _, val in layout.parse_yml_entries(ROOT / "localisation" / fname):
            if "!" in re.sub(r"§.", "", val):
                failures.append(f"english:{fname}:{key}: exclamation mark remains ({val[:80]})")

    assert "nineteenth century" not in en["chr_flavor.30.d"].lower() and "eighteenth-century" not in en["chr_flavor.30.d"].lower(), (
        "chr_flavor.30.d fell back to anachronistic textbook summary"
    )
    assert "alexandria and antioch" in en["russian_orthodox.6.d"].lower() and "percentage points" not in en["russian_orthodox.6.d"].lower(), (
        "russian_orthodox.6.d lost Council of 1666 narrative or regained raw statistics"
    )
    cliche_phrases = (
        "stolen goods across the terrain",
        "so-called renaissance",
        "twin jewels of our empire",
        "model for all of europe",
        "dramatically increased our prestige",
        "tremendous commercial opportunities",
        "in the name of the lord",
        "boosted our warriors' morale",
        "strike fear into the hearts",
        "narrower calculators",
    )
    for key, val in en.items():
        low = val.lower()
        for phrase in cliche_phrases:
            if phrase in low:
                failures.append(f"english:{key}: early-layer cliché phrase remains ({phrase!r})")
    cleaned_descs = (
        "rip_sign_hadiach_accord_desc",
        "rip_sign_kyiv_accord_desc",
        "rip_sign_dniester_accord_desc",
        "rip_diaspora_colonial_settlers_desc",
        "rip_diaspora_colonial_settlers_faith_desc",
        "establish_hajibey_free_port_desc",
        "vln_the_sejmik_asserts_itself_desc",
        "chr_organize_sloboda_desc",
        "chr_establish_enterprise_desc",
        "rip_ro_convene_the_sobor_desc",
        "rip_uc_hold_a_synod_desc",
        "rip_kyiv_convene_the_council_desc",
        "rip_rg_select_desc",
        "rip_rg_confirm_desc",
        "pdl_border_policy.1.desc",
        "orthodox_crusade.5.d",
        "orthodox_crusade.15.d",
        "rip_rg_chr_bell_desc",
        "rip_rg_pdl_patrol_desc",
        "rip_rg_pdl_charter_desc",
        "rip_rg_pdl_mobile_desc",
        "rip_rg_prl_patrol_desc",
        "rip_rg_ods_freight_desc",
        "rip_rg_ods_corsairs_desc",
        "rip_resolution_municipal_charters_desc",
        "rip_resolution_municipal_accounts_desc",
        "rip_resolution_chancery_service_desc",
        "rip_resolution_chancery_rights_desc",
        "rip_resolution_register_muster_desc",
        "rip_resolution_register_settlement_desc",
        "hlc_confirm_the_boyars_in_office_desc",
        "hlc_counter_the_foreign_claimant_desc",
        "hlc_make_an_example_of_a_defiant_boyar_desc",
        "hlc_elevate_the_metropolitan_desc",
        "vln_summon_the_senate_desc",
        "vln_buy_off_a_magnate_house_desc",
        "vln_call_up_the_magnate_banners_desc",
        "plt_seal_the_nomocanon_desc",
        "plt_patronise_the_guild_parishes_desc",
        "plt_call_the_city_assembly_desc",
        "zaz_endow_a_military_monastery_desc",
        "zaz_escort_the_hierarchy_desc",
        "zaz_raise_the_faithful_desc",
        "force_convert_province_decision_desc",
        "russify_province_decision_desc",
        "rip_diaspora_of_rus_desc",
    )
    raw_mech_re = re.compile(r"\b(?:ADM|DIP|MIL)\b|\d+\s+ducats\b|\bcooldown\b|\b1\s+stability\b", re.I)
    for key in cleaned_descs:
        if raw_mech_re.search(en[key]):
            failures.append(f"english:{key}: raw price/cooldown mechanics leaked back into description ({en[key][:80]})")

    for k, val in en.items():
        if k.startswith("rip_rg_") and k.endswith("_desc"):
            if raw_mech_re.search(val) or "shared term:" in val.lower():
                failures.append(f"english:{k}: regional-government description still recites raw mechanics ({val[:80]})")

    assert (ROOT / "gfx/sprite_packs/RIP_regional_sprites.txt").exists(), "RIP_regional_sprites.txt missing"
    for removed_sprite in (
        "+01_western_base_sprites.txt",
        "040_sprites.txt",
        "047_sprites.txt",
        "074_sprites.txt",
        "075_sprites.txt",
    ):
        if (ROOT / "gfx/sprite_packs" / removed_sprite).exists():
            failures.append(f"gfx/sprite_packs/{removed_sprite}: redundant vanilla/DLC spritepack override returned")

    for lang in ("french", "german", "spanish"):
        entries, dups = collect_catalogue(lang)
        failures.extend(dups)
        missing = sorted(set(en) - set(entries))
        stale = sorted(set(entries) - set(en))
        if missing:
            failures.append(f"{lang}: {len(missing)} unintended missing keys (first 5: {missing[:5]})")
        if stale:
            failures.append(f"{lang}: {len(stale)} stale keys not in EN (first 5: {stale[:5]})")

    for lang in ("english", "french", "german", "spanish"):
        entries, _ = collect_catalogue(lang)
        for key in ("KIE", "PROV280", "kiev"):
            if entries.get(key) != "Kyiv":
                failures.append(f"{lang}:{key}: expected visible name Kyiv")
        for key, val in entries.items():
            prose = RUNTIME_MARKUP_RE.sub(" ", val)
            if RETIRED_VISIBLE_TEXT.search(prose) or prose.strip() == "Noted.":
                failures.append(f"{lang}:{key}: retired visible wording ({prose[:80]})")
            if TYPO_SUFFIX_RE.search(key):
                failures.append(f"{lang}:{key}: suspicious key suffix typo")
            if META_ALT_PATTERN.search(val):
                failures.append(f"{lang}:{key}: fourth-wall alt-history label remains ({val[:80]})")
            if MANGLED_PATTERN.search(val):
                failures.append(f"{lang}:{key}: mangled punctuation/formatting remains ({val[:80]})")

    if failures:
        print("LOCALISATION HYGIENE CHECK: FAIL")
        for f in failures[:30]:
            print("  -", f)
        return 1

    print(
        f"LOCALISATION HYGIENE PASS: {len(en)} EN keys, 0 stale FR/DE/ES keys, "
        "0 missing keys, "
        "0 duplicate keys, 0 meta alt-history labels"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
