"""Static contracts for the three sovereign frontier agreements."""

from clausewitz_testlib import named_block, read


actions = read("common/new_diplomatic_actions/RIP_sovereign_accords.txt")
triggers = read("common/scripted_triggers/rip_sovereign_accord_triggers.txt")
effects = read("common/scripted_effects/rip_sovereign_accord_effects.txt")
poland = read("missions/zzz_Poland_Commonwealth_Rework.txt")
kyiv = read("missions/Kyiv_Successors_Missions.txt")
dniester = read("decisions/DniesterEstuaryDecisions.txt")

for route, entry, finale in (
    ("hadiach", poland, "pol_triatomic_commonwealth"),
    ("kyiv", kyiv, "UKR_defensive_league"),
    ("dniester", dniester, "rip_conclude_dniester_accord"),
):
    signature = f"rip_{route}_accord_signed"
    held = f"rip_{route}_accord_held"
    concluded = f"rip_{route}_accord_concluded"
    action = named_block(actions, f"rip_sign_{route}_accord")
    visible = named_block(action, "is_visible")
    assert "require_acceptance = yes" in action
    assert visible.count("is_subject = no") == 2
    assert f"NOT = {{ has_country_flag = {signature} }}" in visible
    assert f"rip_accord_{route}_partner = yes" in named_block(action, "is_allowed")
    outcome = named_block(action, "on_accept")
    assert all(token not in outcome for token in ("create_subject", "change_owner", "inherit"))
    assert f"set_country_flag = {signature}" in outcome
    assert f"modifier = rip_{route}_accord_opinion" in outcome
    assert "rip_update_sovereign_accords = yes" in outcome
    final = named_block(entry, finale)
    assert f"flag = {held} days = 1825" in final
    assert f"set_country_flag = {concluded}" in named_block(final, "effect")
    assert "rip_update_sovereign_accords = yes" in named_block(final, "effect")

active = named_block(triggers, "rip_sovereign_accord_active")
assert "is_subject = no" in active and "any_ally = {" in active
assert "modifier = $opinion$" in named_block(active, "any_ally")
upkeep = named_block(effects, "rip_update_sovereign_accord")
assert "rip_sovereign_accord_active" in upkeep
inactive = named_block(upkeep, "else")
assert "clr_country_flag = $held$" in inactive and "remove_country_modifier = $reward$" in inactive
assert "clr_country_flag = $signed$" in inactive and "set_country_flag = $refused$" in inactive
assert "rip_accord_dniester_fort = yes" in named_block(triggers, "rip_accord_dniester_partner")
assert "owned_by = PREV" in named_block(triggers, "rip_accord_dniester_fort")
assert "NOT = { owns_or_non_sovereign_subject_of = 1756 }" in named_block(dniester, "rip_conclude_dniester_accord")

# The tooltips show each condition by itself, and the countdown is visible.
modifiers = read("common/event_modifiers/rip_sovereign_accord_modifiers.txt")
assert "add_country_modifier = { name = $maturing$ duration = 1825 }" in upkeep
assert "remove_country_modifier = $maturing$" in inactive
for route, entry, finale in (
    ("hadiach", poland, "pol_triatomic_commonwealth"),
    ("kyiv", kyiv, "UKR_defensive_league"),
    ("dniester", dniester, "rip_conclude_dniester_accord"),
):
    final = named_block(entry, finale)
    assert f"rip_{route}_accord_status = yes" in final, route
    assert "provinces_to_highlight" in final and f"modifier = rip_{route}_accord_opinion" in final, route
    assert named_block(modifiers, f"rip_{route}_accord_maturing")
    status = named_block(triggers, f"rip_{route}_accord_status")
    assert f"has_country_flag = rip_{route}_accord_signed" in status, route
    assert f"rip_accord_signatory_status = {{ opinion = rip_{route}_accord_opinion }}" in status, route
assert "rip_kyiv_consolidated_watch" in named_block(kyiv, "UKR_defensive_league")
assert named_block(modifiers, "rip_kyiv_consolidated_watch")
assert "custom_tooltip = rip_compact_league_requirement_tt" in named_block(kyiv, "UKR_princely_compact")

# Every language warns before the single signature. The recipient's consent
# window is covered by check_sovereign_accord_dialogs.
for language, marker in (("english", "Binding choice"), ("french", "Choix définitif"),
                         ("german", "Bindende Wahl"), ("spanish", "Elección vinculante")):
    loc = read(f"localisation/RIP_shared_ruthenian_accords_l_{language}.yml")
    for route in ("hadiach", "kyiv", "dniester"):
        desc = next(line for line in loc.splitlines() if line.startswith(f" rip_sign_{route}_accord_desc:"))
        assert marker in desc, (language, route)
assert "rip_dniester_port_access = yes" in named_block(dniester, "develop_dniester_estuary_trade")
assert "required_missions = { UKR_princely_compact }" in named_block(kyiv, "UKR_defensive_league")
assert "pol_triatomic_commonwealth_realized" in named_block(poland, "pol_crown_ruthenian_integration")
print("SOVEREIGN ACCORDS PASS: voluntary signatories, five-year frontier, conditional rewards, and Crown route.")
