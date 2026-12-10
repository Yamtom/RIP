"""Player-facing localisation QA across EN/FR/DE/ES beyond key-existence checks.

Verifies:
1. CP1252 (Latin-1/Windows-1252) glyph renderability in all localisation/*.yml files
   so EU4 never emits 'Couldn't find Latin1 character' or garbled glyphs.
2. Balanced color markup (§X ... §!) and absence of duplicate 'Cost: Cost:' headings.
3. Placeholder/macro token ([...] and $...$) parity between English and FR/DE/ES.
4. Genuine non-English translation (distinct from EN) for player-critical UI sets:
   consent dialogs, intro event, sovereign accords, church infrastructure labels,
   and 7-hub branching tooltips.
5. Runs church bitmap-font text-fit verification across all 4 languages when EU4 is present.

Note: In-game visual inspection in FR/DE/ES still requires a live EU4 session.
"""

from pathlib import Path
import re

from check_church_text_fit import main as check_church_text_fit
from clausewitz_testlib import ROOT, vanilla_root


ENTRY_RE = re.compile(r'^\s*([^:#\s][^:\s]*):\d*\s+"(.*)"\s*(?:#.*)?$')
OPEN_COLOR_RE = re.compile(r"§[^!]")
TOKEN_RE = re.compile(r"\[[^\]]+\]|\$[A-Za-z0-9_.]+\$")

# Allowed French grammatical gender macros in tr_cossacks_desc where FR needs them.
ALLOWED_PLACEHOLDER_DIFFS = {
    ("french", "tr_cossacks_desc"),
}

CRITICAL_KEYS = (
    # Consent dialogs
    "rip_sign_hadiach_accord_dialog",
    "rip_sign_kyiv_accord_dialog",
    "rip_sign_dniester_accord_dialog",
    # Intro event
    "rip_intro.1.t",
    "rip_intro.1.d",
    "rip_intro.1.a",
    # Sovereign accord mission tooltips
    "POL_hadiach_sovereign_accord_tt",
    "POL_hadiach_sovereign_border_tt",
    "POL_hadiach_sovereign_charters_tt",
    "rip_kyiv_accord_held_tt",
    "rip_dniester_accord_held_tt",
    # Church redesign eastern foundations
    "rip_church_gc_infrastructure",
    "rip_church_gc_infrastructure_button",
    "rip_church_gc_infrastructure_tt",
    "rip_church_gc_infrastructure_button_tt",
    # 7-hub branching tooltips
    "rip_zaz_speculative_course_tt",
    "rip_zaz_only_zaz_irreversible_tt",
    "chr_border_compacts_doctrine_preview_tt",
    "vol_austrian_path_tooltip",
    "vol_constitutional_path_tooltip",
    "uzh_identity_choice_preview_tt",
    "pol_crown_integration_choice_tt",
    "pol_triatomic_union_choice_tt",
    "het_mazepa_swedish_course_tt",
    "rip_diaspora_counterfactual_epilogue_tt",
)


def parse_entries():
    en_map = {}
    lang_maps = {"french": {}, "german": {}, "spanish": {}}
    non_cp1252 = []
    bad_tags = []
    double_cost = []

    for path in sorted((ROOT / "localisation").rglob("*.yml")):
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8-sig")
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or re.match(r"^l_\w+:$", stripped):
                continue
            for ch in line:
                try:
                    ch.encode("cp1252")
                except UnicodeEncodeError:
                    non_cp1252.append((rel, lineno, ch, hex(ord(ch))))
                    break
            match = ENTRY_RE.match(stripped)
            if not match:
                continue
            key, val = match.group(1), match.group(2)
            opens = len(OPEN_COLOR_RE.findall(val))
            closes = val.count("§!")
            if opens != closes:
                bad_tags.append((rel, lineno, key, opens, closes))
            if any(dup in val for dup in ("Cost: Cost:", "Coût : Coût :", "Kosten: Kosten:", "Coste: Coste:")):
                double_cost.append((rel, lineno, key))
            if rel.endswith("_l_english.yml"):
                en_map[key] = val
            else:
                for lang in lang_maps:
                    if rel.endswith(f"_l_{lang}.yml"):
                        lang_maps[lang][key] = val
                        break
    return en_map, lang_maps, non_cp1252, bad_tags, double_cost


def main():
    en_map, lang_maps, non_cp1252, bad_tags, double_cost = parse_entries()
    assert not non_cp1252, f"Non-CP1252 glyphs in localisation: {non_cp1252[:10]}"
    assert not bad_tags, f"Unbalanced § color tags: {bad_tags[:10]}"
    assert not double_cost, f"Duplicate Cost headings: {double_cost[:10]}"

    token_mismatches = []
    untranslated = []
    script_names_file = ROOT / "localisation/RIP_shared_ruthenian_script_names_l_english.yml"
    script_names = tuple(
        match[1]
        for line in script_names_file.read_text(encoding="utf-8-sig").splitlines()
        if (match := ENTRY_RE.fullmatch(line))
    )
    for lang, lmap in lang_maps.items():
        for key, en_val in en_map.items():
            if key not in lmap:
                continue
            l_val = lmap[key]
            if (lang, key) not in ALLOWED_PLACEHOLDER_DIFFS:
                en_toks = sorted(TOKEN_RE.findall(en_val))
                l_toks = sorted(TOKEN_RE.findall(l_val))
                if en_toks != l_toks:
                    token_mismatches.append((lang, key, en_toks, l_toks))
        for key in (*CRITICAL_KEYS, *script_names):
            assert key in en_map, f"Missing EN key {key}"
            assert key in lmap, f"Missing {lang} key {key}"
            if lmap[key] == en_map[key]:
                untranslated.append((lang, key))

    assert not token_mismatches, f"Placeholder token parity failures: {token_mismatches[:10]}"
    assert not untranslated, f"Untranslated critical keys: {untranslated[:10]}"

    if vanilla_root():
        check_church_text_fit()
    print(
        f"PLAYER LOCALISATION QA PASS: {len(en_map)} EN keys checked across FR/DE/ES; "
        f"0 CP1252/tag/token defects; {len(CRITICAL_KEYS)} critical keys and "
        f"{len(script_names)} script labels translated in all 4 languages; "
        "live FR/DE/ES EU4 playtest unverified"
    )


if __name__ == "__main__":
    main()
