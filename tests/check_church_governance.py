"""Execute policy/charter transactions and AI utility gates against source.
This is not a native EU4 test or an AI campaign simulation.
"""
from copy import deepcopy
from church_testlib import World, EFFECTS, TRIGGERS, parse
from clausewitz_testlib import ROOT, read, named_block

class GovernanceWorld(World):
    def condition(self, key, value, scope, root, prev):
        if key == 'religion' and value == 'owner':
            return scope['religion'] == self.countries[scope['owner']]['religion']
        return super().condition(key, value, scope, root, prev)

w = GovernanceWorld(); c = w.country('MOS', 'russian_orthodox')
p = w.province(295, c, 'orthodox'); p['region'] = 'russia_region'
c.update(stability=1, adm_power=200, dip_power=200, num_of_loans=0)
old = p['religion']
w.run('rip_church_crown_appointments_effect', c)
assert c['adm_power'] == 125 and 'rip_church_crown_appointments' in c['modifiers']
w.run('rip_church_crown_appointments_effect', c)
assert c['adm_power'] == 125, 'duplicate click must not charge twice'
w.day = 3649
w.run('rip_church_restore_elections_effect', c)
assert 'rip_church_crown_appointments' in c['modifiers']
w.day = 3650
w.run('rip_church_restore_elections_effect', c)
assert 'rip_church_crown_appointments' not in c['modifiers'] and c['adm_power'] == 50
assert p['religion'] == old
c['modifiers']['rip_church_theological_censorship'] = float('inf')
w.run('rip_church_governance_upkeep_effect', c)
assert 'rip_church_coercion_resistance' in p['modifiers']
c['religion'] = 'catholic'
w.run('rip_church_governance_upkeep_effect', c)
assert 'rip_church_theological_censorship' not in c['modifiers']
assert 'rip_church_coercion_resistance' not in p['modifiers']

# Both negotiating paths have real costs, persist and do not repaint provinces.
for effect, modifier in [('rip_church_full_compact_effect','rip_church_episcopal_guarantees'),
                         ('rip_church_royal_compact_effect','rip_church_royal_concordat')]:
    w = GovernanceWorld(); c = w.country('RUT','greek_catholic')
    c.update(adm_power=200,dip_power=100,stability=1)
    p = w.province(280,c,'orthodox')
    w.run(effect,p)
    assert (c['adm_power'],c['dip_power'],p['religion']) == (125,50,'orthodox')
    assert modifier in p['modifiers']
    w.run(effect,p)
    assert c['adm_power'] == 125
    p['has_missionary'] = True
    w.run('rip_church_governance_upkeep_effect',c)
    assert 'rip_church_compact_broken' in p['flags'] and 'rip_church_broken_promises' in c['modifiers']
    assert modifier not in p['modifiers'] and p['religion'] == 'orthodox'
    before=deepcopy(c)
    w.run('rip_church_governance_upkeep_effect',c)
    assert c == before, 'breach must not charge prestige repeatedly'
    assert not w.gate(TRIGGERS['rip_church_can_pay_compact'],c)

# Insufficient funds never create a free charter.
w = GovernanceWorld(); c=w.country('RUT','greek_catholic'); c.update(adm_power=74,dip_power=50,stability=1)
p=w.province(280,c)
w.run('rip_church_full_compact_effect',p)
assert 'rip_church_compact' not in p['flags']

# Local Mission needs actual work, not merely a non-Orthodox population.
w=GovernanceWorld(); c=w.country('MOS','russian_orthodox'); p=w.province(295,c,'sunni')
assert not w.gate(TRIGGERS['rip_church_ai_local_mission_useful'],c)
p['has_missionary']=True
assert w.gate(TRIGGERS['rip_church_ai_local_mission_useful'],c)
p['religion']='orthodox'
assert not w.gate(TRIGGERS['rip_church_ai_local_mission_useful'],c)

# Network eligibility no longer needs Mission already active: no circular gate.
source=read('common/scripted_triggers/rip_church_nodes_generated.txt')
for name,body in parse(source):
    if name.startswith('rip_church_node_') and name.endswith('_potential'):
        assert ('has_country_flag','rip_church_icon_mission') not in body
        assert ('has_dlc','Cradle of Civilization') in body
assert 'rip_church_ro_potential_network' in TRIGGERS
# Exercise the actual AI dispatcher: idle wrong-faith land is insufficient;
# a live missionary is useful, and removing it shuts Mission down.
w=GovernanceWorld(); c=w.country('MOS','russian_orthodox'); p=w.province(295,c,'sunni')
c.update(ai=True,num_of_loans=0,is_in_important_war=False)
c['variables']['muscovy_fervor']=60
w.run('rip_church_ro_recount_effect',c)
w.run('rip_church_ai_effect',c)
assert 'rip_church_icon_mission' not in c['flags']
p['has_missionary']=True
w.run('rip_church_ai_effect',c)
assert 'rip_church_icon_mission' in c['flags']
p['has_missionary']=False
w.run('rip_church_ai_effect',c)
assert 'rip_church_icon_mission' not in c['flags']

# Breaking a promise changes another Christian state's opinion, even when
# the offender remains Catholic; expiration removes the penalty on refresh.
w=GovernanceWorld(); c=w.country('POL','catholic'); other=w.country('RUT','orthodox')
c['modifiers']['rip_church_broken_promises']=3650
w.run('rip_church_refresh_relations_effect',c)
assert (c['id'],'rip_church_opinion_broken_charter') in other['opinion_modifiers']
w.day=3651
w.run('rip_church_refresh_relations_effect',c)
assert (c['id'],'rip_church_opinion_broken_charter') not in other['opinion_modifiers']

# A normal country-root caller binds its own actor through the standard wrapper.
w=GovernanceWorld(); root_country=w.country('POL','catholic')
neighbor=w.country('RUT','orthodox')
root_country['modifiers']['rip_church_broken_promises']=3650
w.run('rip_church_refresh_relations_effect',root_country)
assert w.targets.get('rip_church_rel_actor') is root_country
assert (root_country['id'],'rip_church_opinion_broken_charter') in neighbor['opinion_modifiers']

# A province event must punish the owner after transfer, not use the province
# as ROOT while rebuilding the owner's relations.
w=GovernanceWorld(); previous=w.country('MOS','orthodox')
owner=w.country('RUT','catholic'); neighbor=w.country('POL','orthodox')
p=w.province(280,previous,'orthodox')
# Model conquest before the province event: its current owner is not its former owner.
p['owner']=owner['id']
p['flags']['rip_church_compact']=w.day
w.run('rip_church_breach_compact_effect',p)
assert 'rip_church_broken_promises' in owner['modifiers']
assert 'rip_church_broken_promises' not in previous['modifiers']
assert (owner['id'],'rip_church_opinion_broken_charter') in neighbor['opinion_modifiers']
assert (previous['id'],'rip_church_opinion_broken_charter') not in neighbor['opinion_modifiers']
w.run('rip_church_refresh_relations_for_current_country_effect',owner)
assert (owner['id'],'rip_church_opinion_broken_charter') in neighbor['opinion_modifiers']

# Monthly governance upkeep gates its province loop behind country-level flags/modifiers.
relations = dict(parse(read('common/scripted_effects/rip_church_diplomacy_effects.txt')))
assert relations['rip_church_refresh_relations_effect'] == [
    ('save_event_target_as', 'rip_church_rel_actor'),
    ('rip_church_refresh_relations_core_effect', 'yes')]
assert relations['rip_church_refresh_relations_for_current_country_effect'] == [
    ('save_event_target_as', 'rip_church_rel_actor'),
    ('rip_church_refresh_relations_core_effect', 'yes')]
core = named_block(
    read('common/scripted_effects/rip_church_diplomacy_effects.txt'),
    'rip_church_refresh_relations_core_effect',
)
# PREV is only the reciprocal opinion target after entering the saved actor's
# scope; it must never identify the actor itself. ROOT/INITIATOR are forbidden.
core_without_reciprocal_targets = core.replace('who = PREV', '')
assert 'event_target:rip_church_rel_actor' in core
assert 'ROOT' not in core_without_reciprocal_targets
assert 'PREV' not in core_without_reciprocal_targets
assert 'INITIATOR' not in core

governance_source = read('common/scripted_effects/rip_church_governance_effects.txt')
breach = named_block(governance_source, 'rip_church_breach_compact_effect')
assert 'rip_church_refresh_relations_for_current_country_effect = yes' in breach
assert 'rip_church_refresh_relations_effect = yes' not in breach
compact_event = named_block(
    read('events/RIP_shared_greek_catholic_ChurchCompact.txt'),
    'province_event',
    occurrence=2,
)
breach_option = named_block(compact_event, 'option', occurrence=2)
assert 'rip_church_breach_compact_effect = yes' in breach_option

# The separate current-country wrapper is reserved for the province-scope
# breach; ordinary callers keep the standard country wrapper.
current_country_calls = []
standard_calls = 0
for folder in ('common', 'events', 'decisions', 'missions'):
    for path in (ROOT / folder).rglob('*.txt'):
        source = path.read_bytes()
        if b'rip_church_refresh_relations_for_current_country_effect = yes' in source:
            current_country_calls.append(path.relative_to(ROOT).as_posix())
        standard_calls += source.count(b'rip_church_refresh_relations_effect = yes')
assert current_country_calls == ['common/scripted_effects/rip_church_governance_effects.txt']
assert standard_calls > 1, 'ordinary callers must remain on the standard wrapper'

upkeep_src = named_block(read('common/scripted_effects/rip_church_governance_effects.txt'), 'rip_church_governance_upkeep_effect')
outer_if = named_block(upkeep_src, 'hidden_effect')
assert 'has_country_flag = rip_church_has_compact_province' in outer_if
assert 'has_country_flag = rip_church_coercion_active' in outer_if
assert not any(line.startswith('  every_owned_province') for line in outer_if.splitlines()), \
    'every_owned_province must stay gated inside a country-level if'

w = GovernanceWorld(); mng = w.country('MNG', 'confucian')
mp = w.province(1816, mng, 'confucian')
mng_before = deepcopy(mng); mp_before = deepcopy(mp)
w.run('rip_church_governance_upkeep_effect', mng)
assert mng == mng_before and mp == mp_before, 'unrelated countries must skip the monthly province loop untouched'

w = GovernanceWorld(); c = w.country('RUT', 'greek_catholic')
c.update(adm_power=200, dip_power=100, stability=1)
p = w.province(280, c, 'orthodox')
w.run('rip_church_full_compact_effect', p)
assert 'rip_church_has_compact_province' in c['flags']
p['flags'].pop('rip_church_compact')
w.run('rip_church_governance_upkeep_effect', c)
assert 'rip_church_has_compact_province' not in c['flags']
# Breaking a promise from province scope (e.g. rip_church_compact.2.b) must
# bind the country actor via event_target rather than leaking province ROOT.
w=GovernanceWorld(); c=w.country('POL','catholic'); other=w.country('RUT','orthodox')
p=w.province(280,c,'orthodox')
p['flags']['rip_church_compact'] = w.day
w.run('rip_church_breach_compact_effect',p)
assert 'rip_church_broken_promises' in c['modifiers']
assert w.targets.get('rip_church_rel_actor') is c
assert (c['id'],'rip_church_opinion_broken_charter') in other['opinion_modifiers']

print('PASS: governance cost/cooldown, confessional cleanup, both charter paths, breach idempotence, majority preservation, Mission usefulness and non-circular network gates.')
