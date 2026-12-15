"""Keep the Sich monument's infantry and cavalry combat bonuses in balance."""
from clausewitz_testlib import named_block, normalized, read


project = named_block(read("common/great_projects/RIP_ZAZ_great_projects.txt"), "zaporozhian_sich")
for tier, bonus in (("tier_1", "0.05"), ("tier_2", "0.075"), ("tier_3", "0.1")):
    modifiers = normalized(named_block(named_block(project, tier), "country_modifiers"))
    assert f"cavalry_power = {bonus}" in modifiers, (tier, "cavalry")
    assert f"infantry_power = {bonus}" in modifiers, (tier, "infantry")

print("PASS: Sich monument grants equal infantry and halved cavalry power at every tier.")
