"""Static checks for the Kyiv agreements and tag transitions. No EU4 simulation."""
import re
from clausewitz_testlib import named_block, read

decisions = read('decisions/RIP_KIE_Compacts.txt')
modifiers = read('common/triggered_modifiers/RIP_KIE_Compacts.txt')
shared = read('missions/Kyiv_Shared_Missions.txt')
later = read('missions/Kyiv_Successors_Missions.txt')
record = read('common/scripted_effects/rip_kie_compacts.txt')

for file, tag, count in [('KyivTriggers', 'KRU', 4), ('RuthenianNation', 'UKR', 1),
                         ('RIP_StateSymbolsDecisions', 'RUT', 1)]:
    text = read(f'decisions/{file}.txt')
    assert len(re.findall(r'rip_kie_record_missions_effect = yes\s+change_tag = ' + tag, text)) == count
    assert not re.search(r'(clr_country_flag|remove_country_modifier) = rip_kie_', text)
hook = named_block(read('common/scripted_effects/01_scripted_effects_for_on_actions.txt'), 'on_change_tag_effect')
assert 'rip_kie_' not in hook
for mission, flag in [('KIE_brotherhood_schools', 'rip_kie_city_schools'), ('KIE_cossack', 'rip_kie_host_mustered')]:
    assert f'mission_completed = {mission}' in record
    assert f'set_country_flag = {flag}' in record and f'set_country_flag = {flag}' in named_block(shared, mission)
    assert f'has_country_flag = {flag}' in decisions
assert 'is_year = 1632' in named_block(later, 'KIE_mohyla_academy')
assert 'remove_province_modifier = orthodox_printing_press' in named_block(later, 'KIE_ruthenian_baroque')
bindery = named_block(decisions, 'rip_kie_bindery')
assert 'has_province_modifier = KIE_lavra_printing_press' in bindery
assert 'has_province_modifier = orthodox_printing_press' in bindery
assert 'remove_province_modifier = orthodox_printing_press' in bindery
assert 'add_adm_power = 25' in bindery
event_mods = read('common/event_modifiers/RIP_KIE_Compacts.txt')
for mod_name, attrs in [
    ('rip_kie_parish_titles', ('local_unrest = -2', 'local_tax_modifier = -0.1', 'local_missionary_strength = -0.02')),
    ('rip_kie_joint_registry', ('local_unrest = -1', 'local_autonomy = -0.05')),
    ('rip_kie_watch', ('land_maintenance_modifier = 0.01',)),
]:
    mod_block = named_block(event_mods, mod_name)
    for attr in attrs:
        assert attr in mod_block, (mod_name, attr)
for name in ['sees', 'inventory']:
    block = named_block(decisions, 'rip_kie_' + name)
    assert 'is_year = 1620' in block
    assert 'religion = greek_catholic' in block
    assert 'duration = 7300' in block
    assert ('treasury = 100' if name == 'sees' else 'adm_power = 75') in block
    assert 'NOT = { has_country_flag = rip_kie_sees_settled }' in block
    assert 'set_country_flag = rip_kie_sees_settled' in block
    assert '280 = { controlled_by = ROOT religion = greek_catholic }' in block
    assert '289 = { controlled_by = ROOT religion = orthodox }' in block
    assert 'change_religion' not in block
for name in ['court', 'governor', 'renew']:
    block = named_block(decisions, 'rip_kie_' + name)
    assert 'name = rip_kie_watch duration = 3650' in block
    assert 'treasury = 75' in block and 'mil_power = 50' in block
    if name != 'renew':
        assert 'is_year = 1648' in block and 'has_country_flag = kyiv_path_cesarstvo' in block
        for other in ('court', 'governor'):
            assert 'NOT = { has_country_flag = rip_kie_' + other + ' }' in block
        assert f'set_country_flag = rip_kie_{name}' in block
        active = named_block(modifiers, 'rip_kie_' + name + '_active')
        assert f'has_country_flag = rip_kie_{name}' in active
        assert 'has_country_modifier = rip_kie_watch' in active and 'tag = ' not in active
    else:
        assert 'NOT = { has_country_modifier = rip_kie_watch }' in block
        assert 'set_country_flag' not in block
    for city in (289, 290, 2407):
        condition = str(city) + ' = { owned_by = ROOT controlled_by = ROOT }'
        assert condition in block
        if name != 'renew':
            assert condition in active
for lang in ['english','french','german','spanish']:
    loc = read(f'localisation/RIP_KIE_compacts_l_{lang}.yml')
    for decision in re.findall(r'^\t(rip_kie_\w+) =', decisions, re.M):
        for suffix in ('title', 'desc'):
            assert f' {decision}_{suffix}:' in loc
print('PASS: Kyiv agreements, school progression, watch and six tag transitions (static)')
