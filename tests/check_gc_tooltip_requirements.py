"""Verify Greek Catholic tooltip checks mirror the actual action gates."""
import re

from church_testlib import World, parse
from clausewitz_testlib import keyed_blocks, read


custom = read("customizable_localization/RIP_shared_greek_catholic_church.txt")
checks = {}
for _, block in keyed_blocks(custom, "defined_text"):
    entries = dict(parse(block)[0][1])
    name = entries.get("name", "")
    if name.startswith("GetChurchCheck"):
        texts = [dict(value) for key, value in parse(block)[0][1] if key == "text"]
        assert len(texts) == 2
        assert texts[0]["localisation_key"] == "rip_church_requirement_met"
        assert texts[1]["localisation_key"] == "rip_church_requirement_missing"
        checks[name.removeprefix("GetChurchCheck")] = texts[0]["trigger"]

union = dict(parse(read("common/scripted_triggers/rip_church_union_triggers.txt")))
icons = dict(parse(read("common/scripted_triggers/rip_church_gc_interaction_triggers.txt")))
curia = dict(parse(read("common/scripted_triggers/rip_church_gc_curia_triggers.txt")))

def action_requirements(*names):
    return [item for name in names for item in checks[name]]

assert action_requirements("Faith", "SettlementOpen", "UnionYears", "Integration", "Stability",
                           "Peace", "OrthodoxRights", "CatholicRights", "OrthodoxAlly") == union["rip_church_can_ecumenism"]
assert action_requirements("Faith", "Capacity", "IconFree") == icons["rip_church_gc_can_activate_icons"]
assert action_requirements("Faith", "SynodFree", "Capacity", "Treasury75", "Peace") == union["rip_church_gc_can_infrastructure"]
assert action_requirements("Faith", "SynodFree", "Capacity", "Treasury100", "Peace", "SynodCommunity") == union["rip_church_gc_can_coexistence"]
assert action_requirements("Faith", "Rome") == curia["rip_church_gc_curia_contact"][:2]
assert action_requirements("Peace", "DeputationCooldown", "Treasury50") == curia["rip_church_gc_can_depute_to_curia"][1:]
assert action_requirements("Peace", "GiftCooldown", "Treasury100") == curia["rip_church_gc_can_offer_gift_to_holy_see"][1:]

world = World()
country = world.country("KIE", "greek_catholic")
for amount, expected in ((0.069, False), (0.07, True)):
    country["patriarch_authority"] = amount
    assert world.gate(checks["Capacity"], country) is expected
for days, expected in ((1824, False), (1825, True)):
    world.day = days
    country["flags"]["rip_church_gc_deputation_sent"] = 0
    assert world.gate(checks["DeputationCooldown"], country) is expected

targets = {
    "rip_church_gui_ecumenism_tt": ("UnionYears", "Integration", "OrthodoxRights", "CatholicRights", "OrthodoxAlly"),
    "rip_church_gc_icon_liturgy_button_tt": ("Faith", "Capacity", "IconFree"),
    "rip_church_gc_native_privileges_button_tt": ("Peace", "SynodFree", "Capacity", "Treasury75", "Treasury100", "SynodCommunity"),
    "rip_church_gui_contact_history_tt": ("Peace", "Rome", "Treasury50", "DeputationCooldown"),
}
for language in ("english", "french", "german", "spanish"):
    text = read(f"localisation/replace/RIP_shared_church_redesign_l_{language}.yml")
    assert '£yes£ §G' in text and '£no£ §R' in text
    for key, names in targets.items():
        line = re.search(rf'(?m)^ {key}:0 "([^"]*)"', text)[1]
        for name in names:
            assert f"[Root.GetChurchCheck{name}]" in line, (language, key, name)

print("GC TOOLTIP PASS: independent requirement markers match action gates and boundary fixtures.")
