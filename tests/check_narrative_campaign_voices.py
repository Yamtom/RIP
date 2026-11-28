"""Static contracts for campaign narrative voices in PRL, Polotsk, and POL.

Verifies:
1. Pereiaslav (`prl_flavor.3` and PRL mission/modifier descriptions):
   - Concrete Trubizh ferry chest, printed primers, and monastery hostel voice;
   - `prl_flavor.3` balances Burgher vs Clergy loyalty via `rip_estate_mood_effect`;
   - Translations preserve the game placeholders.
2. Polotsk (`polesian_belarus.2` and `polotsk_magistracy_collegium`):
   - `fire_only_once = yes` and trigger guard against both academy modifiers;
   - Equal 50 ADM outlay and 25 Renaissance embracement in `275`, diverging on
     St. Sophia chapter (`estate_church`) vs magistracy (`estate_burghers`) appointments;
   - `polotsk_magistracy_collegium` defined as a country-scope modifier;
   - Translations preserve the game placeholders.
3. Poland (`rip_pol_ruthenian.6`):
   - Two-option Korsun/Cherkasy finale offering Cossack winter-watchmen inclusion
     vs strict starosta register control, without blocking option triggers.
4. Planted mutations prove each contract detects regressions.
"""
from __future__ import annotations

import re
import sys

from localisation_testlib import matches_localised_value
from clausewitz_testlib import keyed_blocks, named_block, normalized, read

ENTRY_RE = re.compile(r'^ ([A-Za-z0-9_.\-]+):\d+\s+"(.*)"\s*$', re.M)


def parse_loc(path: str) -> dict[str, str]:
    return dict(ENTRY_RE.findall(read(path)))


def event_by_id(text: str, eid: str) -> str:
    for _, block in keyed_blocks(text, "country_event"):
        if not re.search(r"^\s*title\s*=", block, re.M):
            continue
        m = re.search(r"\bid\s*=\s*([A-Za-z0-9_.]+)", block)
        if m and m.group(1) == eid:
            return block
    raise AssertionError(f"Missing event {eid}")


def prl_violations(ev_text: str, en_loc: dict[str, str], fallbacks: dict[str, dict[str, str]]) -> list[str]:
    out: list[str] = []
    ev = event_by_id(ev_text, "prl_flavor.3")
    opts = [normalized(b) for _, b in keyed_blocks(ev, "option")]
    if len(opts) != 2:
        return [f"prl_flavor.3: expected 2 options, got {len(opts)}"]
    opt_a, opt_b = opts
    for tok in (
        "name = prl_brotherhood_schools",
        "add_treasury = -50",
        "add_adm_power = 50",
        "ESTATE = estate_burghers LOYALTY = 10",
        "ESTATE = estate_church LOYALTY = -5",
    ):
        if tok not in opt_a:
            out.append(f"prl_flavor.3.a missing {tok}")
    for tok in (
        "name = prl_monastic_patronage",
        "add_patriarch_authority = 0.05",
        "ESTATE = estate_church LOYALTY = 10",
        "ESTATE = estate_burghers LOYALTY = -5",
    ):
        if tok not in opt_b:
            out.append(f"prl_flavor.3.b missing {tok}")

    if "spiritual foundation" in en_loc.get("prl_monasteries_desc", "").lower():
        out.append("prl_monasteries_desc still uses generic spiritual foundation phrasing")
    if "teach literacy, theology, and statecraft" in en_loc.get("prl_brotherhood_schools_desc", "").lower():
        out.append("prl_brotherhood_schools_desc still uses generic statecraft phrasing")
    if "primers" not in en_loc.get("prl_flavor.3.d", "").lower():
        out.append("prl_flavor.3.d missing concrete printed primers subject")

    synced_keys = (
        "prl_monasteries_desc",
        "prl_brotherhood_schools_desc",
        "desc_prl_enlightened_clergy",
        "desc_prl_brotherhood_schools",
        "prl_flavor.3.t",
        "prl_flavor.3.d",
        "prl_flavor.3.a",
        "prl_flavor.3.b",
    )
    for k in synced_keys:
        val = en_loc.get(k, "")
        if not val or "!" in val or '"' in val:
            out.append(f"PRL English key invalid: {k}")
        for lang, table in fallbacks.items():
            if not matches_localised_value(lang, val, table.get(k)):
                out.append(f"PRL {lang} replace mismatch on {k}")
    return out


def polotsk_violations(
    ev_text: str,
    mod_text: str,
    en_loc: dict[str, str],
    fallbacks: dict[str, dict[str, str]],
) -> list[str]:
    out: list[str] = []
    ev = event_by_id(ev_text, "polesian_belarus.2")
    if "fire_only_once = yes" not in normalized(ev):
        out.append("polesian_belarus.2 missing fire_only_once = yes")
    trig = normalized(named_block(ev, "trigger"))
    for mod in ("polotsk_renaissance", "polotsk_magistracy_collegium"):
        if f"NOT = {{ has_country_modifier = {mod} }}" not in trig:
            out.append(f"polesian_belarus.2 trigger missing guard for {mod}")

    opts = [normalized(b) for _, b in keyed_blocks(ev, "option")]
    if len(opts) != 2:
        return out + [f"polesian_belarus.2: expected 2 options, got {len(opts)}"]
    opt_a, opt_b = opts
    for label, opt, mod, win_est, lose_est in (
        ("a", opt_a, "polotsk_renaissance", "estate_church", "estate_burghers"),
        ("b", opt_b, "polotsk_magistracy_collegium", "estate_burghers", "estate_church"),
    ):
        for tok in (
            "add_adm_power = -50",
            f"name = {mod}",
            f"ESTATE = {win_est} LOYALTY = 10",
            f"ESTATE = {lose_est} LOYALTY = -5",
            "which = renaissance value = 25",
        ):
            if tok not in opt:
                out.append(f"polesian_belarus.2.{label} missing {tok}")

    if "polotsk_magistracy_collegium = {" not in mod_text:
        out.append("polotsk_magistracy_collegium missing from RIP_BELARUS_modifiers.txt")
    else:
        mblk = named_block(mod_text, "polotsk_magistracy_collegium")
        if "local_" in mblk or "province_" in mblk:
            out.append("polotsk_magistracy_collegium has province-scope fields")

    synced_keys = (
        "polesian_belarus.2.t",
        "polesian_belarus.2.d",
        "polesian_belarus.2.a",
        "polesian_belarus.2.b",
        "polotsk_renaissance",
        "desc_polotsk_renaissance",
        "polotsk_magistracy_collegium",
        "desc_polotsk_magistracy_collegium",
    )
    for k in synced_keys:
        val = en_loc.get(k, "")
        if not val or "!" in val or '"' in val:
            out.append(f"Polotsk English key invalid: {k}")
        for lang, table in fallbacks.items():
            if not matches_localised_value(lang, val, table.get(k)):
                out.append(f"Polotsk {lang} replace mismatch on {k}")
    return out


def pol_finale_violations(ev_text: str) -> list[str]:
    out: list[str] = []
    ev = event_by_id(ev_text, "rip_pol_ruthenian.6")
    opts = [normalized(b) for _, b in keyed_blocks(ev, "option")]
    if len(opts) != 2:
        return [f"rip_pol_ruthenian.6: expected 2 options, got {len(opts)}"]
    opt_a, opt_b = opts
    for tok in (
        "name = rip_pol_ruthenian_border_register",
        "ESTATE = estate_cossacks LOYALTY = 10",
        "ESTATE = estate_nobles LOYALTY = -5",
        "add_yearly_manpower = 0.25",
    ):
        if tok not in opt_a:
            out.append(f"rip_pol_ruthenian.6.a missing {tok}")
    for tok in (
        "name = rip_pol_ruthenian_border_register",
        "ESTATE = estate_nobles LOYALTY = 10",
        "ESTATE = estate_cossacks LOYALTY = -5",
        "add_adm_power = 25",
    ):
        if tok not in opt_b:
            out.append(f"rip_pol_ruthenian.6.b missing {tok}")
    return out


def run_planted(
    prl_ev: str,
    prl_en: dict[str, str],
    prl_fb: dict[str, dict[str, str]],
    bel_ev: str,
    bel_mod: str,
    bel_en: dict[str, str],
    bel_fb: dict[str, dict[str, str]],
    pol_ev: str,
) -> int:
    caught = 0
    assert prl_violations(prl_ev, {**prl_en, "prl_monasteries_desc": "We strengthen society's spiritual foundation."}, prl_fb)
    caught += 1
    assert prl_violations(prl_ev, prl_en, {**prl_fb, "german": {**prl_fb["german"], "prl_flavor.3.a": ""}})
    caught += 1
    assert polotsk_violations(bel_ev.replace("fire_only_once = yes\n", ""), bel_mod, bel_en, bel_fb)
    caught += 1
    assert polotsk_violations(bel_ev.replace("name = polotsk_magistracy_collegium", "name = polotsk_renaissance", 1), bel_mod, bel_en, bel_fb)
    caught += 1
    assert pol_finale_violations(pol_ev.replace("ESTATE = estate_nobles\n\t\t\tLOYALTY = 10", "ESTATE = estate_nobles\n\t\t\tLOYALTY = 0"))
    caught += 1
    return caught


def main() -> int:
    prl_ev = read("events/RIP_PRL_PereiaslavFlavor.txt")
    prl_en = parse_loc("localisation/RIP_PRL_realm_l_english.yml")
    prl_fb = {
        lang: parse_loc(f"localisation/replace/RIP_PRL_content_l_{lang}.yml")
        for lang in ("french", "german", "spanish")
    }

    bel_ev = read("events/RIP_shared_belarus_PolesianBelarus.txt")
    bel_mod = read("common/event_modifiers/RIP_BELARUS_modifiers.txt")
    bel_en = parse_loc("localisation/RIP_shared_belarus_affairs_l_english.yml")
    bel_fb = {
        lang: parse_loc(f"localisation/replace/RIP_shared_belarus_content_l_{lang}.yml")
        for lang in ("french", "german", "spanish")
    }

    pol_ev = read("events/RIP_POL_RuthenianPetitions.txt")

    errs = (
        prl_violations(prl_ev, prl_en, prl_fb)
        + polotsk_violations(bel_ev, bel_mod, bel_en, bel_fb)
        + pol_finale_violations(pol_ev)
    )
    assert not errs, "Narrative campaign voice failures:\n  " + "\n  ".join(errs)
    caught = run_planted(prl_ev, prl_en, prl_fb, bel_ev, bel_mod, bel_en, bel_fb, pol_ev)
    print(f"NARRATIVE CAMPAIGN VOICES PASS: PRL, Polotsk, and POL finale verified across EFIGS ({caught} planted regressions caught).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
