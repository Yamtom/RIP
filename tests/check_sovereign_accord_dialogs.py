"""Recipient-facing English offers and their mission-tile contracts."""

import re
from pathlib import Path

from clausewitz_testlib import named_block, read


ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "localisation/RIP_shared_ruthenian_sovereign_dialogs_l_english.yml"
raw = path.read_bytes()
assert raw.startswith(b"\xef\xbb\xbfl_english:\r\n")
assert b"\n" not in raw.replace(b"\r\n", b"")
text = raw.decode("utf-8-sig")
dialogs = dict(re.findall(r'^\s*(rip_sign_\w+_accord_dialog):0 "([^"\r\n]*)"', text, re.M))
assert len(dialogs) == 3
for lang in ("french", "german", "spanish"):
    fallback = ROOT / f"localisation/replace/RIP_shared_ruthenian_sovereign_dialogs_l_{lang}.yml"
    fallback_raw = fallback.read_bytes()
    assert fallback_raw.startswith(b"\xef\xbb\xbf" + f"l_{lang}:\r\n".encode())
    assert b"\n" not in fallback_raw.replace(b"\r\n", b"")
    fallback_dialogs = dict(re.findall(
        r'^\s*(rip_sign_\w+_accord_dialog):0 "([^"\r\n]*)"',
        fallback_raw.decode("utf-8-sig"), re.M,
    ))
    assert fallback_dialogs == dialogs, lang

actions = read("common/new_diplomatic_actions/RIP_sovereign_accords.txt")
triggers = read("common/scripted_triggers/rip_sovereign_accord_triggers.txt")
effects = read("common/scripted_effects/rip_sovereign_accord_effects.txt")
poland = read("missions/zzz_Poland_Commonwealth_Rework.txt")
kyiv = read("missions/Kyiv_Successors_Missions.txt")
decision = read("decisions/DniesterEstuaryDecisions.txt")
opinion = read("common/opinion_modifiers/rip_sovereign_accord_opinions.txt")
tile = read("localisation/RIP_shared_ruthenian_accords_l_english.yml")

for route, payment, finale, name in (
    ("hadiach", 200, poland, "pol_triatomic_commonwealth"),
    ("kyiv", 150, kyiv, "UKR_defensive_league"),
    ("dniester", 300, decision, "rip_conclude_dniester_accord"),
):
    key = f"rip_sign_{route}_accord_dialog"
    dialog = dialogs[key]
    assert "[This.GetName]" in dialog
    for token in (f"{payment} ducats", "5 mutual trust", "15 opinion",
                  "no fixed end", "1825 days", "monthly check",
                  "falls below 75", "alliance ends", "subject",
                  "pay no ducats or diplomatic power", "resume with us",
                  "replacement partner may be approached only after five years if our state ceases to exist"):
        assert token.lower() in dialog.lower(), (key, token)
    action = named_block(actions, f"rip_sign_{route}_accord")
    assert "require_acceptance = yes" in action
    accept = named_block(action, "on_accept")
    assert f"add_treasury = -{payment}" in accept
    assert "add_dip_power = -50" in accept
    recipient = named_block(accept, "FROM")
    assert f"add_treasury = {payment}" in recipient
    assert f"modifier = rip_{route}_accord_opinion" in recipient
    assert "add_trust = { who = FROM value = 5 mutual = yes }" in accept
    decline = named_block(action, "on_decline")
    assert f"set_country_flag = rip_{route}_accord_refused" in decline
    assert not any(token in decline for token in ("add_treasury", "add_dip_power", "add_trust"))
    assert "opinion = 15" in named_block(opinion, f"rip_{route}_accord_opinion")
    final = named_block(finale, name)
    assert f"flag = rip_{route}_accord_held days = 1825" in final
    assert "is_at_war = no" in final

active = named_block(triggers, "rip_sovereign_accord_active")
assert "is_subject = no" in active
assert "has_country_flag = $signed$" in active and "$partner$ = yes" in active
assert "has_opinion_modifier = { who = ROOT modifier = $opinion$ }" in active
def expanded(name):
    """A partner trigger plus the named conditions its tooltips list one by one."""
    block = named_block(triggers, name)
    return block + "".join(expanded(part) for part in re.findall(r"\b(rip_accord_\w+) = yes", block))


for partner in ("rip_accord_border_partner", "rip_accord_dniester_partner"):
    block = expanded(partner)
    for token in ("is_subject = no", "alliance_with = ROOT",
                  "has_opinion = { who = ROOT value = 75 }",
                  "controlled_by = owner", "has_fort_building_trigger = yes",
                  "owned_by = ROOT", "controlled_by = ROOT"):
        assert token in block, (partner, token)
    assert "is_at_war = no" not in block
eligible = named_block(triggers, "rip_hadiach_eligible_partner")
assert "region = ruthenia_region" in eligible
for token in ("tag = HET", "tag = ZAZ", "rip_diaspora_eligible_culture = yes", "primary_culture = byelorussian"):
    assert token in eligible
kyiv_partner = expanded("rip_accord_kyiv_partner")
assert "OR = { owns = 279 owns = 289 owns = 2961 }" in kyiv_partner
assert "owned_by = PREV" in expanded("rip_accord_dniester_partner")
upkeep = named_block(effects, "rip_update_sovereign_accord")
assert "clr_country_flag = $held$" in named_block(upkeep, "else")
assert "remove_country_modifier = $reward$" in named_block(upkeep, "else")
assert "clr_country_flag = $signed$" in named_block(upkeep, "else")
assert "set_country_flag = $refused$" in named_block(upkeep, "else")
assert "on_monthly_pulse" in read("common/on_actions/RIP_sovereign_accords_on_actions.txt")

# The earlier tiles only require a live accord. The five-year requirement is
# an additional, later sovereign route, not a condition on those tiles or on
# the subject-based alternative to the finale.
for mission in ("pol_ruthenian_compact", "pol_hadiach_commission"):
    trigger = named_block(named_block(poland, mission), "trigger")
    assert "tooltip = POL_hadiach_sovereign_accord_tt" in trigger
    assert "rip_hadiach_accord_live = yes" in trigger
    assert "rip_hadiach_accord_held" not in trigger
final = named_block(poland, "pol_triatomic_commonwealth")
final_trigger = named_block(final, "trigger")
assert "rip_hadiach_accord_live = yes" in final_trigger
assert "flag = rip_hadiach_accord_held days = 1825" in final_trigger
assert "any_subject_country = {" in final_trigger
assert re.search(r'POL_hadiach_sovereign_accord_tt:0 "[^"]*1825 days[^"]*other conditions', tile)
kyiv_trigger = named_block(named_block(kyiv, "UKR_defensive_league"), "trigger")
assert "tooltip = rip_kyiv_accord_held_tt" in kyiv_trigger
assert "required_missions = { UKR_princely_compact }" in named_block(kyiv, "UKR_defensive_league")
assert "is_at_war = no" in named_block(decision, "rip_conclude_dniester_accord")

for lang in ("english", "french", "german", "spanish"):
    local = read(f"localisation/RIP_shared_ruthenian_accords_l_{lang}.yml")
    for key in ("POL_hadiach_sovereign_accord_tt", "POL_hadiach_sovereign_border_tt",
                "rip_kyiv_accord_held_tt", "rip_dniester_accord_held_tt"):
        match = re.search(rf'^\s*{key}:0 "([^"\r\n]*)"', local, re.M)
        assert match and "75" in match.group(1) and "1825" in match.group(1), (lang, key)
    charters = re.search(r'^\s*POL_hadiach_sovereign_charters_tt:0 "([^"\r\n]*)"', local, re.M)
    assert charters and "75" in charters.group(1), lang

print("SOVEREIGN ACCORD DIALOGS PASS: recipient scope, upkeep, and later mission route.")
