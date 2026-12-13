"""Verify common/governments/00_governments.txt registration sync against vanilla 1.37.5.

Checks that:
  1. Custom mechanics live in separate common/government_mechanics/rip_*.txt files
     and never override vanilla 00_*.txt mechanics files.
  2. republic_mechanic (R0), rip_cossacks_reform (R1), and
     rip_hetman_cossacks_reform (R1) are properly registered in 00_governments.txt.
  3. When installed EU4 1.37.x is available:
     - All vanilla reforms remain registered;
     - All retained vanilla reforms keep their exact vanilla tier slots;
     - Every added reform in 00_governments.txt matches a live definition in
       common/government_reforms/*.txt (and vice versa);
     - Non-reform_levels headers and pre_dharma_mapping stay in sync with vanilla
       except for reviewed additions.
"""
from __future__ import annotations

import re
import sys

from check_government_reviews import reform_tiers
from clausewitz_testlib import ROOT, named_block, normalized, read, vanilla_read, vanilla_root

REVIEWED_VANILLA_REPLACEMENTS = set()

REVIEWED_PRE_DHARMA_ADDITIONS = {
    "siversk_veche_reform": "Siversk Veche mapping in pre_dharma_mapping",
}


def _header_without_reform_levels(governments_text: str, gov_name: str) -> str:
    body = normalized(named_block(governments_text, gov_name))
    return re.sub(r"\breform_levels\s*=\s*\{.*", "", body).strip()


def _pre_dharma_keys(governments_text: str) -> dict[str, str]:
    block = named_block(governments_text, "pre_dharma_mapping")
    entries: dict[str, str] = {}
    for match in re.finditer(r"(?m)^\s*([a-z0-9_]+)\s*=\s*\{([^}]*)\}", block):
        entries[match.group(1)] = normalized(match.group(2))
    return entries


def _defined_reforms(directory) -> set[str]:
    found: set[str] = set()
    for path in sorted(directory.glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        found.update(re.findall(r"^([a-z0-9_]+)\s*=\s*\{", text, re.M))
    return found


def _defined_mechanics(directory) -> dict[str, str]:
    found: dict[str, str] = {}
    for path in sorted(directory.glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for name in re.findall(r"^([a-z0-9_]+)\s*=\s*\{", text, re.M):
            found[name] = path.name
    return found


def main() -> int:
    mod_gov = read("common/governments/00_governments.txt")
    mod_tiers = reform_tiers(mod_gov)

    # --- 1. Mod-side separation of registration and behavior ---
    assert "R0" in mod_tiers.get("republic_mechanic", set()), mod_tiers.get("republic_mechanic")
    assert "R1" in mod_tiers.get("rip_cossacks_reform", set()), mod_tiers.get("rip_cossacks_reform")
    assert "R1" in mod_tiers.get("rip_hetman_cossacks_reform", set()), mod_tiers.get("rip_hetman_cossacks_reform")

    assert "R1" in mod_tiers["cossacks_reform"]
    assert "rip_republic_mechanic" not in mod_tiers

    mech_files = sorted(p.name for p in (ROOT / "common/government_mechanics").glob("*.txt"))
    assert mech_files and all(name.startswith("rip_") for name in mech_files), (
        f"Custom mechanics should use separate rip_*.txt files: {mech_files}"
    )
    mod_mechanics = _defined_mechanics(ROOT / "common/government_mechanics")

    cossacks_text = read("common/government_reforms/RIP_shared_cossack_government_reforms.txt")
    cossacks_block = named_block(cossacks_text, "rip_cossacks_reform")
    assert "government_abilities =" in cossacks_block
    for mech in re.findall(r"government_abilities\s*=\s*\{([^}]*)\}", cossacks_block):
        for token in re.findall(r"[a-z0-9_]+", mech):
            assert token in mod_mechanics or token == "cossacks_mechanic", token

    het_text = read("common/government_reforms/RIP_HET_authority_reform.txt")
    het_block = named_block(het_text, "rip_hetman_cossacks_reform")
    assert "rip_het_authority_mechanic" in het_block and "rip_het_authority_mechanic" in mod_mechanics
    for res_mech in (
        "rip_municipal_resolutions_mechanic",
        "rip_chancery_resolutions_mechanic",
        "rip_register_resolutions_mechanic",
    ):
        assert res_mech in mod_mechanics, res_mech

    # --- 2. Installed vanilla 1.37.x comparison ---
    installed = vanilla_root()
    if installed is None:
        print("GOVERNMENT REGISTRY SYNC: PASS (mod-only contract); SKIP vanilla diff (no installed EU4)")
        return 0

    van_gov = vanilla_read("common/governments/00_governments.txt")
    # Keep Sarai's costs, tiers and vanilla owners in sync with the installed game.
    sarai = named_block(vanilla_read("common/great_projects/01_monuments.txt"), "city_of_sarai")
    assert sarai.count("has_reform = cossacks_reform") == 3
    expected_sarai = sarai.replace("has_reform = cossacks_reform",
                                   "has_reform = cossacks_reform has_reform = rip_cossacks_reform "
                                   "has_reform = rip_hetman_cossacks_reform")
    expected_sarai = expected_sarai.replace("owner = {\n", "owner = {\n\t\t\texists = yes\n", 3)
    expected_sarai = re.sub(r"owner\s*=\s*\{\s*OR\s*=", "owner = { exists = yes OR =", expected_sarai)
    actual_sarai = named_block(read("common/great_projects/zz_RIP_city_of_sarai.txt"), "city_of_sarai")
    assert normalized(actual_sarai) == normalized(expected_sarai), "Sarai override drift"
    van_tiers = reform_tiers(van_gov)
    van_defs = _defined_reforms(installed / "common/government_reforms")
    mod_defs = _defined_reforms(ROOT / "common/government_reforms")

    van_mech_files = {p.name for p in (installed / "common/government_mechanics").glob("*.txt")}
    mech_overrides = sorted(set(mech_files) & van_mech_files)
    assert not mech_overrides, f"Unexpected vanilla government_mechanics override: {mech_overrides}"

    dropped = set(van_tiers) - set(mod_tiers)
    assert dropped == set(REVIEWED_VANILLA_REPLACEMENTS), (
        f"Unreviewed vanilla reform removals in 00_governments.txt: "
        f"extra={sorted(dropped - set(REVIEWED_VANILLA_REPLACEMENTS))}, "
        f"missing={sorted(set(REVIEWED_VANILLA_REPLACEMENTS) - dropped)}"
    )

    retained = sorted(set(van_tiers) & set(mod_tiers))
    tier_drifts = [
        (r, sorted(van_tiers[r]), sorted(mod_tiers[r]))
        for r in retained
        if mod_tiers[r] != van_tiers[r]
    ]
    assert not tier_drifts, f"Vanilla reform tier drift detected: {tier_drifts[:10]}"

    added = set(mod_tiers) - set(van_tiers)
    missing_defs = sorted(added - mod_defs)
    assert not missing_defs, f"00_governments.txt registers undefined reforms: {missing_defs}"
    unregistered_custom = sorted((mod_defs - van_defs) - added - {"rip_republic_mechanic"})
    assert not unregistered_custom, f"Custom reforms missing from 00_governments.txt: {unregistered_custom}"

    for gov_name in ("monarchy", "theocracy", "tribal", "native"):
        assert _header_without_reform_levels(mod_gov, gov_name) == _header_without_reform_levels(van_gov, gov_name), (
            f"Header mismatch in {gov_name}"
        )

    mod_rep_hdr = _header_without_reform_levels(mod_gov, "republic")
    van_rep_hdr = _header_without_reform_levels(van_gov, "republic")
    assert mod_rep_hdr == van_rep_hdr, "Unexpected drift in republic header"

    mod_pd = _pre_dharma_keys(mod_gov)
    van_pd = _pre_dharma_keys(van_gov)
    assert set(van_pd).issubset(mod_pd), f"Dropped pre_dharma_mapping keys: {sorted(set(van_pd) - set(mod_pd))}"
    pd_drifts = [k for k in van_pd if mod_pd[k] != van_pd[k]]
    assert not pd_drifts, f"Modified vanilla pre_dharma_mapping entries: {pd_drifts}"
    pd_added = set(mod_pd) - set(van_pd)
    assert pd_added == set(REVIEWED_PRE_DHARMA_ADDITIONS), (
        f"Unreviewed pre_dharma_mapping additions: {sorted(pd_added)}"
    )

    print(
        f"GOVERNMENT REGISTRY SYNC: PASS ({len(retained)} retained vanilla reforms across exact tiers, "
        f"{len(dropped)} reviewed replacements, {len(added)} custom registrations, "
        f"0 government_mechanics overrides against installed EU4)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
