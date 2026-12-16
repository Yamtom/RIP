"""Guard dynasty preservation and synchronized Kyiv historical context."""
import re
from localisation_testlib import matches_localised_value
from clausewitz_testlib import keyed_blocks, named_block, normalized, read

event = read('events/RIP_KIE_KIEmission.txt')
assert 'set_dynasty' not in event
assert event.count('name = M_UKR_Events.1.') == 7

def entries(path):
    return dict(re.findall(r'^ ([\w.]+):\d+ "(.*)"$', read(path), re.M))

english = entries('localisation/RIP_KIE_realm_l_english.yml')
anchors = {
    'M_UKR_Events.1.d': ('Gediminids', 'preserves the ruling dynasty'),
    'KIE_integrate_novgorod_desc': ('Mykhailo Olelkovych', '1470-1471', 'surviving Kyivan throne'),
    'KIE_byzantine_relations_desc': ('Isidore', '1439', 'Florence'),
    'KIE_cossack_desc': ('1492', 'Dashkevych', '1533', 'reigning prince'),
    'kyiv_succession_history.4.d': ('1471', 'voivodeship'),
}
for key, words in anchors.items():
    assert all(word in english[key] for word in words), key
for val in english.values():
    low = val.lower()
    assert 'alternate history' not in low and 'alternative-history' not in low, val
keys = set(anchors) | {k for k in english if k.startswith(('M_UKR_Events.1.', 'desc_UKR_', 'UKR_rurikovich', 'UKR_gedyminovich', 'UKR_jagiellon', 'KIE_dynasty', 'KIE_cossack', 'KIE_byzantine_relations', 'KIE_integrate_novgorod', 'kyiv_succession_history.4.'))}
for language in ('french', 'german', 'spanish'):
    fallback = entries(f'localisation/replace/RIP_KIE_content_l_{language}.yml')
    for key in keys:
        assert matches_localised_value(language, english[key], fallback[key]), (language, key)
for text in english.values():
    assert 'as do all Eastern European rulers' not in text
print('PASS: Kyiv historical context and dynasty preservation (static only)')

dnieper_events = {
    re.search(r'(?m)^\s*id\s*=\s*(kyiv_dnieper_history\.\d+)', block)[1]: block
    for _, block in keyed_blocks(read('events/RIP_shared_ruthenian_KyivDnieperHistorical.txt'), 'country_event')
}
collegium = dnieper_events['kyiv_dnieper_history.9']
descriptions = [normalized(block) for _, block in keyed_blocks(collegium, 'desc')]
assert descriptions == [
    'desc = { trigger = { NOT = { has_country_flag = rip_kie_school_pact } } desc = kyiv_dnieper_history.9.d }',
    'desc = { trigger = { has_country_flag = rip_kie_school_pact } desc = kyiv_dnieper_history.9.d_hulevychivna }',
], descriptions
assert 'Halshka Hulevychivna' not in english['kyiv_dnieper_history.9.d']
assert 'Halshka Hulevychivna' in english['kyiv_dnieper_history.9.d_hulevychivna']
for _, route in keyed_blocks(dnieper_events['kyiv_dnieper_history.1'], 'option'):
    establishes_network = 'set_country_flag = dnieper_trade_network_established' in route
    tooltip = 'rip_dnieper_trade_network_tt' if establishes_network else 'rip_dnieper_trade_network_deferred_tt'
    assert f'custom_tooltip = {tooltip}' in route and tooltip in english

byz = named_block(read('missions/Kyiv_Missions.txt'), 'KIE_byzantine_relations')
trigger = named_block(byz, 'trigger')
alive = named_block(trigger, 'if')
assert 'exists = BYZ' in alive and 'alliance_with = BYZ' in alive
assert 'is_rival = root' in alive and 'has_country_flag = rip_kie_byz_primacy_declared' in alive
assert 'insulted' not in alive, 'the rivalry path must not ask the player to send an insult'
dead = named_block(trigger, 'else')
assert 'advisor = theologian' in dead
kyiv = named_block(dead, '280')
assert 'owned_by = ROOT' in kyiv
assert 'has_building = temple' in kyiv and 'has_building = cathedral' in kyiv
assert '1453' not in trigger

diaspora = read('missions/zzzzzzz_RuthenianDiaspora_Missions.txt')
from pathlib import Path

cells = set()
for group in re.findall(r'(?m)^(RIP_diaspora_missions_\d+) =', diaspora):
    series = named_block(diaspora, group)
    slot = int(re.search(r'\bslot = (\d+)', series)[1])
    for row in re.findall(r'\bposition = (\d+)', series):
        cell = (slot, int(row))
        assert cell not in cells, ('diaspora overlap', cell)
        cells.add(cell)
assert len(cells) == 15
for path in (Path(__file__).resolve().parents[1] / 'missions').glob('*.txt'):
    script = re.sub(r'#[^\n]*', '', path.read_text(encoding='utf-8-sig'))
    for key, value in re.findall(r'\b(slot|position)\s*=\s*(-?\d+)\b', script):
        assert int(value) >= 1 and (key != 'slot' or int(value) <= 5), (path, key, value)
print('PASS: Byzantine fallback, mission coordinates and diaspora layout')
