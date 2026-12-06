"""Build EU4 1.37 idea-file overrides while keeping RIP's individual sets editable."""
import argparse
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "00_country_ideas.txt": ("KIE_ideas", "CHR_ideas", "ZAZ_ideas"),
    "zz_group_ideas.txt": ("ruthenian_ideas", "cossack_ideas"),
}


# Vanilla leaves a shared idea's body as a commented-out modifier line; the effect
# itself lives in the set named by the note. Restate those notes as prose so the
# override carries no dead script. (old snippet, new snippet, expected count).
SHARED_IDEA_NOTES = {
    "00_country_ideas.txt": (
        ("\t\t#state_maintenance_modifier = -0.15 #in HAN_ideas",
         "\t\t# Shared idea: its effect (state_maintenance_modifier -0.15) is defined in HAN_ideas.", 2),
        ("\t\t#diplomatic_reputation = 1 #in BRU_ideas",
         "\t\t# Shared idea: its effect (diplomatic_reputation +1) is defined in BRU_ideas.", 1),
        ("\t\t#land_attrition = -0.20 (effect taken in OIR_ideas)",
         "\t\t# Shared idea: its effect (land_attrition -0.20) is defined in OIR_ideas.", 1),
        ("\t\t#global_manpower_modifier = 0.25 (effect taken in OIR idea)",
         "\t\t# Shared idea: its effect (global_manpower_modifier +0.25) is defined in OIR_ideas.", 1),
        ("        #cavalry_power = 0.15 same as Epirus",
         "        # Shared idea: its effects (cavalry_power +0.15, cav_to_inf_ratio +0.25) are defined in EPI_ideas.", 1),
        ("franconian_wine = { #in WBG_ideas\n\t\t#production_efficiency = 0.1\n",
         "franconian_wine = {\n\t\t# Shared idea: its effect (production_efficiency +0.1) is defined in WBG_ideas.\n", 1),
    ),
    "zz_group_ideas.txt": (
        ("\t\t#production_efficiency = 0.1 #Uses bonus from Tripuran ideas",
         "\t\t# Shared idea: its effect (production_efficiency +0.1) is defined in TPR_ideas (Tripura).", 1),
        ("\t\t#land_attrition = -0.20 (effect taken in OIR_ideas)",
         "\t\t# Shared idea: its effect (land_attrition -0.20) is defined in OIR_ideas.", 1),
        ("\t\t#core_creation = -0.25 (effect taken in CHG_ideas)",
         "\t\t# Shared idea: its effect (core_creation -0.25) is defined in CHG_ideas.", 1),
        ("\t\t#manpower_recovery_speed = 0.2 (effect taken in GLH_ideas)",
         "\t\t# Shared idea: its effect (manpower_recovery_speed +0.2) is defined in GLH_ideas.", 1),
        ("\t\t#global_manpower_modifier = 0.25 (effect taken in OIR_ideas)",
         "\t\t# Shared idea: its effect (global_manpower_modifier +0.25) is defined in OIR_ideas.", 1),
        ("\t\t#Effects from BTS Ideas\n\t\t#embargo_efficiency = 0.1\n\t\t#privateer_efficiency = 0.15\n",
         "\t\t# Shared idea: its effects (embargo_efficiency +0.1, privateer_efficiency +0.15) are defined in BTS_ideas.\n", 1),
    ),
}


def restate_shared_idea_notes(source, filename):
    for old, new, expected in SHARED_IDEA_NOTES.get(filename, ()):
        found = source.count(old)
        if found != expected:
            raise ValueError(f"{filename}: expected {expected} of {old.strip()!r}, found {found}; re-audit vanilla")
        source = source.replace(old, new)
    return source


def build(vanilla, filename, groups):
    raw = (vanilla / "common/ideas" / filename).read_bytes()
    try:
        source = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        source = raw.decode("cp1252")
    source = source.replace("\r\n", "\n")
    if filename == "00_country_ideas.txt":
        # Drop only inactive donor examples. An active line stops the block match.
        source = re.sub(r"(?m)^\t#british_merchant_navy = \{\n(?:\t#[^\n]*\n)*?\t#\}\n", "", source)
        source = source.replace("\t\t#caravan_power = 0.2\n", "")
        source = re.sub(r"(?m)^#ERANA_ideas = \{\n(?:#[^\n]*\n)*?^#\}\n", "", source)
        source = re.sub(
            r"(?m)^\t#hanguel_alphabet = \{\n(?:\t#[^\n]*\n)*?\t#kor_economy_reform = \{\n(?:\t#[^\n]*\n)*?\t#\}\n",
            "",
            source,
        )
        source = source.replace(
            "\tSAR_and_COR = { #defined in SAR_ideas\n#\t\tae_impact = -0.1\n\t}\n",
            "\tSAR_and_COR = { #defined in SAR_ideas\n\t}\n",
        )
        source = source.replace(
            "\tthe_shroud_of_turin = { #effect in SAV_ideas\n#\t\tpapal_influence = 1\n#\t\tprestige = 0.5\n\t}\n",
            "\tthe_shroud_of_turin = { #effect in SAV_ideas\n\t}\n",
        )
        source = source.replace(
            "\tans_restore_the_burgraviate = {\n\t\t# ae_impact = -0.1\n\t}\n",
            "\tans_restore_the_burgraviate = {\n\t}\n",
        )
        source = source.replace(
            "\tans_franconian_reformers = {\n\t\t# religious_unity = 0.1\n\t\t# church_power_modifier = 0.1\n\t}\n",
            "\tans_franconian_reformers = {\n\t}\n",
        )
        source = source.replace(
            "\t\t#state_maintenance_modifier = -0.15 #in HAN_ideas\n",
            "\t\t# Modifier inherited from HAN_ideas: grants state_maintenance_modifier of -0.15.\n",
        )
        source = source.replace(
            "\t\t#diplomatic_reputation = 1 #in BRU_ideas\n",
            "\t\t# Modifier inherited from BRU_ideas: grants diplomatic_reputation of 1.\n",
        )
        source = source.replace(
            "\t\t#land_attrition = -0.20 (effect taken in OIR_ideas)\n",
            "\t\t# Modifier inherited from OIR_ideas: grants land_attrition of -0.20.\n",
        )
        source = source.replace(
            "\t\t#global_manpower_modifier = 0.25 (effect taken in OIR idea)\n",
            "\t\t# OIR provides the 25% manpower bonus; this idea entry has no separate effect.\n",
        )
        source = source.replace(
            "        #cavalry_power = 0.15 same as Epirus\n",
            "        # This 15% cavalry bonus mirrors Epirus's idea but is not active in this entry.\n",
        )
    for group in groups:
        # Vanilla closes these top-level groups at column zero.
        pattern = rf"^{group}\s*=\s*\{{[^\n]*\n.*?^\}}[ \t]*$"
        source, count = re.subn(pattern, f"# {group} is defined in RIP's separate idea file.",
                                source, flags=re.M | re.S)
        if count != 1:
            raise ValueError(f"{filename}: expected one {group}, found {count}")
    source = restate_shared_idea_notes(source, filename)
    lines = [line.rstrip() for line in source.splitlines()]
    return "# Generated by tools/build_kyiv_idea_overrides.py for EU4 1.37.5.\n" + "\n".join(lines).rstrip() + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vanilla", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for filename, groups in FILES.items():
        target = ROOT / "common/ideas" / filename
        result = build(args.vanilla, filename, groups)
        if args.check:
            if target.read_text(encoding="utf-8") != result:
                raise SystemExit(f"Stale override: {filename}")
        else:
            target.write_text(result, encoding="utf-8", newline="\n")
