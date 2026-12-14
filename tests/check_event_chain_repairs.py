"""Source contracts for the Ruina, Hetmanate and Cossack incident repairs."""
from pathlib import Path
import re
from clausewitz_testlib import keyed_blocks, named_block, normalized, read

ROOT = Path(__file__).resolve().parents[1]


def event(filename, event_id):
    text = (ROOT / 'events' / filename).read_text(encoding='utf-8')
    matches = [block for _, block in keyed_blocks(text, 'country_event')
               if re.search(r'^\s*title\s*=', block, re.M)
               and re.search(r'^\s*id\s*=\s*(\S+)', block, re.M).group(1) == event_id]
    assert len(matches) == 1, event_id
    return matches[0]


ruina = event('RIP_HET_Ruina.txt', 'ruina_events.2')
bridge = named_block(named_block(ruina, 'immediate'), 'if')
assert 'tag = CHR' in named_block(bridge, 'limit')
assert 'set_country_flag = chernihiv_ruina_resolved' in bridge
assert 'id = chr_flavor.18' in bridge
choice = event('RIP_CHR_Chernihiv.txt', 'chr_flavor.18')
assert 'NOT = { has_country_flag = chr_ruina_path_selected }' in normalized(named_block(choice, 'trigger'))

# Province-targeted damage must cover the same area when it starts, pulses and ends.
ruina_triggers = read('common/scripted_triggers/rip_ruina_triggers.txt')
state_core = named_block(ruina_triggers, 'rip_ruina_state_core')
for area in ('east_dniepr_area', 'chernigov_area', 'west_dniepr_area',
             'podolia_volhynia_area', 'zaporizhia_area'):
    assert f'area = {area}' in state_core
assert 'province_id = 4244' in state_core and 'is_state_core = ROOT' in state_core
disaster = named_block(read('common/disasters/shared_ruthenian_disasters.txt'), 'chernihiv_ruina')
for name in ('can_start', 'progress', 'can_end'):
    assert 'rip_ruina_state_core = yes' in named_block(disaster, name)
progress = named_block(disaster, 'progress')
assert len(list(keyed_blocks(progress, 'modifier'))) == 7
assert '350 = 0' in named_block(disaster, 'on_monthly')
relief = event('RIP_HET_Ruina.txt', 'ruina_events.5')
condition = normalized(named_block(named_block(relief, 'trigger'), 'any_owned_province').partition('{')[2])
for _, choice_block in keyed_blocks(relief, 'option'):
    target = named_block(choice_block, 'random_owned_province')
    assert normalized(named_block(target, 'limit').partition('{')[2]) == condition

# The disaster chooses a temporary patron. The council chooses the mission tree.
missions = (ROOT / 'missions/Chernihiv_Missions.txt').read_text(encoding='utf-8')
assert 'chr_ruina_path_' not in missions
for series, doctrine, guardianship in (
    ('chr_missions_2_diplomatic', 'diplomatic', 'chr_commonwealth_guardianship'),
    ('chr_missions_2_frontier', 'militarized', 'chr_muscovite_guardianship'),
):
    branch = named_block(missions, series)
    assert f'has_country_flag = chr_border_compacts_{doctrine}_path' in named_block(branch, 'potential')
    for _, trigger in keyed_blocks(branch, 'trigger'):
        assert f'has_country_modifier = {guardianship}' not in trigger

review = event('RIP_CHR_Chernihiv.txt', 'chr_flavor.36')
assert not re.search(r'(?:set|clr)_country_flag\s*=\s*chr_border_compacts_\w+_path', review)
council = event('RIP_CHR_Chernihiv.txt', 'chr_flavor.38')
for _, option in keyed_blocks(council, 'option'):
    assert 'swap_non_generic_missions = yes' in option
    assert 'set_country_flag = chr_border_doctrine_confirmed' in option
    assert 'NOT = { has_country_flag = chr_border_doctrine_confirmed }' in normalized(option)

count = 0
for filename, event_id, areas in [
    ('RIP_HET_HetmanateFlavor.txt', 'het_flavor.8', ['east_dniepr_area', 'west_dniepr_area']),
    ('RIP_HET_HetmanateEnhanced.txt', 'het_enhanced.3', ['east_dniepr_area', 'west_dniepr_area']),
    ('RIP_HET_HetmanateMoldovanExpansion.txt', 'het_moldova.3', ['moldavia_area']),
]:
    for area in areas:
        for _, block in keyed_blocks(event(filename, event_id), area):
            assert 'owned_by = ROOT' in named_block(block, 'limit'), (event_id, area)
            count += 1
assert count == 6

reckoning = event('RIP_ZAZ_ZaporizhiaFlavor.txt', 'zaz_flavor.18')
trigger = normalized(named_block(reckoning, 'trigger'))
assert 'fire_only_once = yes' in reckoning
assert 'is_year = 1775' in trigger and 'NOT = { is_year = 1780 }' in trigger
assert 'is_year = 1770' not in trigger
assert 'owns = 283' in trigger
assert 'exists = RUS' in trigger
assert 'OR = { war_with = RUS is_subject_of = RUS }' in trigger
assert 'NOT = { has_country_flag = zaz_final_reckoning_resolved }' in trigger
assert 'set_country_flag = zaz_final_reckoning_resolved' in named_block(reckoning, 'immediate')
for bypass in ['has_institution', 'current_age', 'army_tradition', 'controlled_by']:
    assert bypass not in trigger

incident = event('RIP_shared_cossack_CossackRevolts.txt', 'zaz.4')
assert 'declare_war_with_cb' not in incident
guard = normalized(named_block(named_block(incident, 'if'), 'limit'))
for required in ['tag = TUR', 'exists = PLC', 'is_subject = no',
                 'PLC = { is_subject = no }', 'NOT = { war_with = PLC }',
                 'NOT = { truce_with = PLC }', 'NOT = { alliance_with = PLC }',
                 'NOT = { has_casus_belli = { target = PLC type = cb_insult } }']:
    assert required in guard, required
assert 'add_casus_belli = { target = PLC type = cb_insult months = 12 }' in normalized(incident)

hadiach = 'RIP_HET_Hadiach.txt'
hadiach_options = {
    re.search(r'name = (hadiach\.1\.\w)', option).group(1): option
    for _, option in keyed_blocks(event(hadiach, 'hadiach.1'), 'option')
}
withdraw = named_block(hadiach_options['hadiach.1.c'], 'event_target:hadiach_ruthenia')
assert 'grant_independence = yes' in withdraw
assert 'id = hadiach.7' in named_block(withdraw, 'country_event')
assert 'id = hadiach.2' not in withdraw
assert 'id = hadiach.2' in hadiach_options['hadiach.1.b']
assert 'id = hadiach.2' in event(hadiach, 'hadiach.6')
assert 'is_subject_of = FROM' in named_block(event(hadiach, 'hadiach.2'), 'trigger')
withdrawal_notice = event(hadiach, 'hadiach.7')
assert 'is_triggered_only = yes' in withdrawal_notice
assert 'rip_hadiach_thinned' not in withdrawal_notice

chronicles = 'RIP_HET_HetmanateLegacyEras.txt'
for chapter in range(1, 5):
    after = named_block(event(chronicles, f'het_legacy_eras.{chapter}'), 'after')
    sequel = named_block(after, 'country_event')
    assert f'id = het_legacy_eras.{chapter + 1}' in sequel and 'days = 20' in sequel
assert 'mazepa_golden_age' not in event(chronicles, 'het_legacy_eras.3')
first_volume = named_block(event(chronicles, 'het_legacy_eras.5'), 'after')
assert normalized(first_volume) == 'after = { set_country_flag = het_legacy_eras_completed }'

history = read('history/countries/HET - Hetmanate.txt')
for chapter, name, start_date, milestone in (
    (6, 'pereiaslav', '1654.1.8', 'pereiaslav_treaty_signed'),
    (7, 'mazepa', '1709.7.8', 'mazepa_independence_attempted'),
    (8, 'collegium', '1722.1.1', 'collegium_established'),
):
    appendix = event(chronicles, f'het_legacy_eras.{chapter}')
    trigger = named_block(appendix, 'trigger')
    reviewed = f'het_legacy_{name}_reviewed'
    historical = f'het_legacy_{name}_in_history'
    assert 'is_triggered_only = yes' not in appendix
    assert 'months = 2' in named_block(appendix, 'mean_time_to_happen')
    assert 'rip_het_chronicles_compiled = yes' in trigger
    assert f'NOT = {{ has_country_flag = {reviewed} }}' in normalized(trigger)
    assert f'set_country_flag = {reviewed}' in named_block(appendix, 'immediate')
    assert f'has_country_flag = {milestone}' in named_block(trigger, 'OR')
    assert f'has_country_flag = {historical}' in named_block(trigger, 'OR')
    assert f'set_country_flag = {historical}' in named_block(history, start_date)
    assert 'has_country_modifier' not in trigger

from church_testlib import parse

def nested(entries):
    for key, value in entries:
        yield key, value
        if isinstance(value, list):
            yield from nested(value)

for path in (ROOT / 'events').glob('*.txt'):
    for kind, body in parse(path.read_text(encoding='utf-8-sig')):
        if kind not in ('country_event', 'province_event') or dict(body).get('hidden') == 'yes':
            continue
        for key, option in body:
            if key != 'option':
                continue
            if any(call in ('country_event', 'province_event')
                   for block, effects in nested(option) if block == 'hidden_effect'
                   for call, value in nested(effects)):
                assert any(k == 'custom_tooltip' for k,v in option), (path.name, dict(option).get('name'))

print('PASS: event chains and visible options with hidden follow-up events')
