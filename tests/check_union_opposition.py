"""The Brest proposal's Orthodox refusal has a direct political consequence."""
import re

from clausewitz_testlib import keyed_blocks, named_block, normalized, read
from church_testlib import World, parse


events = read('events/RIP_shared_greek_catholic_UniateChurch.txt')
interference = next(
    block for _, block in keyed_blocks(events, 'country_event')
    if re.search(r'(?m)^\s*id\s*=\s*uniate_church\.8\s*$', block)
)
ignored = next(
    block for _, block in keyed_blocks(interference, 'option')
    if 'name = uniate_church.8.b' in block
)
ignored_effects = [(key, value) for key, value in parse(ignored)[0][1]
                   if key not in ('name', 'ai_chance')]
for religion, supports, should_oppose in (
    ('orthodox', False, True), ('catholic', False, True),
    ('catholic', True, False), ('greek_catholic', False, False),
):
    world = World()
    country = world.country('KIE', religion)
    other = world.country('POL', 'greek_catholic')
    if supports:
        country['flags']['rip_church_supports_union'] = world.day
    world.execute(ignored_effects, country)
    assert ('rip_church_opposes_union' in country['flags']) == should_oppose
    if should_oppose:
        assert ('POL', 'rip_church_opinion_union_opposition') in country['opinion_modifiers']
        assert ('KIE', 'rip_church_opinion_union_opposition') in other['opinion_modifiers']

# An old save can contain both flags; startup/monthly initialization repairs it
# and removes its stale bilateral opposition opinions.
for religion, supports, should_clean in (
    ('greek_catholic', False, True), ('catholic', True, True),
    ('orthodox', False, False), ('catholic', False, False),
):
    world = World()
    country = world.country('KIE', religion)
    other = world.country('POL', 'greek_catholic')
    for flag in ('rip_church_opposes_union', 'rip_church_removed_mechanics_retired',
                 'rip_church_ro_resource_names_v2', 'rip_church_v3_migrated',
                 'rip_church_compact_flag_backfilled', 'rip_church_union_founded'):
        country['flags'][flag] = world.day
    if supports:
        country['flags']['rip_church_supports_union'] = world.day
    world.run('rip_church_refresh_relations_effect', country)
    pair = ('POL', 'rip_church_opinion_union_opposition')
    reverse_pair = ('KIE', 'rip_church_opinion_union_opposition')
    assert pair in country['opinion_modifiers']
    assert reverse_pair in other['opinion_modifiers']
    world.run('rip_church_v3_initialize_effect', country)
    assert ('rip_church_opposes_union' not in country['flags']) == should_clean
    assert (pair not in country['opinion_modifiers']) == should_clean
    assert (reverse_pair not in other['opinion_modifiers']) == should_clean
    world.run('rip_church_v3_initialize_effect', country)
    assert (pair not in country['opinion_modifiers']) == should_clean

# Each Catholic patronage path clears opposition and refreshes the current
# country, including Uzhhorod's province-rooted event.
for path, name, province_root in (
    ('common/scripted_effects/rip_church_sponsor_effects.txt', 'rip_church_sponsor_union_effect', False),
    ('common/scripted_effects/rip_church_union_effects.txt', 'rip_church_complete_florence_effect', False),
    ('common/scripted_effects/rip_uzh_union_effects.txt', 'rip_uzh_union_accept_effect', True),
):
    source = named_block(read(path), name)
    assert 'set_country_flag = rip_church_supports_union' in source
    def find_cleanup(nodes):
        for key, value in nodes:
            if not isinstance(value, list):
                continue
            if (key == 'if' and ('clr_country_flag', 'rip_church_opposes_union') in value
                    and any(k.startswith('rip_church_refresh_relations') for k, _ in value)):
                yield (key, value)
            yield from find_cleanup(value)
    cleanup, = find_cleanup(parse(source)[0][1])
    world = World()
    country = world.country('HAB', 'catholic')
    other = world.country('KIE', 'greek_catholic')
    province = world.province(1952, country)
    country['flags']['rip_church_opposes_union'] = world.day
    country['flags']['rip_church_supports_union'] = world.day
    world.run('rip_church_refresh_relations_effect', country)
    assert ('KIE', 'rip_church_opinion_union_opposition') in country['opinion_modifiers']
    world.execute([cleanup], country, root=province if province_root else country)
    assert 'rip_church_opposes_union' not in country['flags']
    assert ('KIE', 'rip_church_opinion_union_opposition') not in country['opinion_modifiers']
    assert ('HAB', 'rip_church_opinion_union_opposition') not in other['opinion_modifiers']

proposal = next(
    block for _, block in keyed_blocks(events, 'country_event')
    if re.search(r'(?m)^\s*id\s*=\s*uniate_church\.1\s*$', block)
)
refusal = next(
    block for _, block in keyed_blocks(proposal, 'option')
    if 'name = uniate_church.1.b' in block
)
assert 'set_country_flag = uniate_union_rejected' in refusal
assert 'add_country_modifier = { name = orthodox_revival_movement duration = 5475 }' in normalized(refusal)
assert 'add_prestige = 10' in refusal
assert 'pursuing_uniate_union' not in refusal
proposal_acceptance = next(
    block for _, block in keyed_blocks(proposal, 'option')
    if 'name = uniate_church.1.a' in block
)
assert 'set_country_flag = pursuing_uniate_union' in proposal_acceptance
assert 'provincial_uniate_resistance' not in proposal_acceptance

council = next(
    block for _, block in keyed_blocks(events, 'country_event')
    if re.search(r'\bid\s*=\s*([^\s}]+)', block)[1] == 'uniate_church.2'
    and re.search(r'(?m)^\s*title\s*=', block)
)
council_options = {
    re.search(r'name\s*=\s*(uniate_church\.2\.[abc])', block)[1]: block
    for _, block in keyed_blocks(council, 'option')
    if re.search(r'name\s*=\s*(uniate_church\.2\.[abc])', block)
}
forced_policy = council_options['uniate_church.2.a']
rite_compact = council_options['uniate_church.2.b']
assert 'rip_church_forced_integration' in forced_policy
resistance_target = next(
    block for _, block in keyed_blocks(forced_policy, 'every_owned_province')
    if 'provincial_uniate_resistance' in block
)
assert 'religion = orthodox' in named_block(resistance_target, 'limit')
assert 'name = provincial_uniate_resistance duration = 3650' in normalized(resistance_target)
assert 'provincial_uniate_resistance' not in rite_compact
assert 'rip_church_forced_integration' not in rite_compact
assert 'rip_church_historical_east_effect = yes' in rite_compact
assert 'dual_communion_compromise' in rite_compact
english_localisation = read('localisation/RIP_shared_greek_catholic_union_l_english.yml')
assert 'bishops' in english_localisation.split('uniate_church.1.a:0', 1)[1].splitlines()[0].lower()
assert 'royal decree' in english_localisation
assert 'Eastern rite' in english_localisation and 'Latinization' in english_localisation

modifier = named_block(
    read('common/event_modifiers/uniate_church_modifiers.txt'),
    'orthodox_revival_movement',
)
assert 'diplomatic_reputation = -1' in modifier

localisation = read('localisation/RIP_shared_greek_catholic_union_l_english.yml')
assert "weakens our diplomatic standing for fifteen years" in localisation
assert 'orthodox_revival_movement:0 "Orthodox Revival Movement"' in localisation
assert "diplomatic standing by 1 for 15 years" in localisation

# The historic Brest narrative is carried by the three event blocks below.
# Keep this contract tied to keys actually referenced by the events, not merely
# to plausible-looking strings in the large shared localisation file.
brest_events = [
    block for _, block in keyed_blocks(events, 'country_event')
    if re.search(r'(?m)^\s*id\s*=\s*uniate_church\.[123]\s*$', block)
]
brest_keys = set(re.findall(
    r'\b(?:title|desc|name)\s*=\s*(uniate_church\.[123]\.[a-z])',
    '\n'.join(brest_events),
))
localised_brest_keys = set(re.findall(
    r'(?m)^\s*(uniate_church\.[123]\.[a-z]):0',
    localisation,
))
assert brest_keys == localised_brest_keys, (brest_keys, localised_brest_keys)
proposal_text = next(
    line for line in localisation.splitlines()
    if line.startswith(' uniate_church.1.d:')
)
council_text = next(
    line for line in localisation.splitlines()
    if line.startswith(' uniate_church.2.d:')
)
resistance_text = next(
    line for line in localisation.splitlines()
    if line.startswith(' uniate_church.3.d:')
)
for detail in ('1595', '1596', 'Michael Rahoza', 'Hypatius Potii',
               'Cyril Terlecki', 'Gedeon Balaban', 'Michael Kopystensky',
               'Clement VIII'):
    assert detail in proposal_text or detail in council_text, detail
assert 'separate assemblies' in council_text
assert 'Byzantine rite' in council_text
assert 'No province changes faith by this act alone' in council_text
for association in (
    'Lutsk and Cyril Terlecki',
    'Berestia and Hypatius Potii',
    'Pinsk and Pelchynskyi',
    'Kholm and Zbyruiskyi',
):
    assert association in council_text, association
assert 'local and uneven' in resistance_text
print('PASS: Brest refusal cost, active localization keys, episcopal positions, 1595–96 sequence, council split and bounded reach')

# The later parish event is a local mission, not an automatic province
# conversion. Name the affected place in its title, as the diocesan agreement
# chain does, while keeping its existing modifier-only outcome.
parish_mission = next(
    block for _, block in keyed_blocks(events, 'province_event')
    if re.search(r'(?m)^\s*id\s*=\s*uniate_church\.10\s*$', block)
)
assert 'name = uniate_church.10.a' in parish_mission
assert 'change_religion' not in parish_mission
assert 'name = greek_catholic_diocese' in parish_mission
assert 'uniate_church.10.t:0 "The Parish Mission in [Root.GetName]"' in localisation

# The separate opposition choice is the autonomous brotherhoods outcome in
# event .3, not the earlier .1.b refusal (whose existing cost is diplomatic).
resolution = next(
    block for _, block in keyed_blocks(events, 'country_event')
    if re.search(r'(?m)^\s*id\s*=\s*uniate_church\.3\s*$', block)
)
assert 'has_country_flag = pursuing_uniate_union' in resolution
options = {
    re.search(r'name\s*=\s*(uniate_church\.3\.[abc])', block)[1]: block
    for _, block in keyed_blocks(resolution, 'option')
    if re.search(r'name\s*=\s*(uniate_church\.3\.[abc])', block)
}
assert 'set_country_flag = orthodox_brotherhoods_suppressed' in options['uniate_church.3.a']
assert 'set_country_flag = orthodox_brotherhoods_resisted' in options['uniate_church.3.b']
opposition = options['uniate_church.3.c']
assert 'set_country_flag = orthodox_brotherhoods_autonomous' in opposition
assert 'add_country_modifier = { name = orthodox_brotherhood_resistance duration = 7300 }' in normalized(opposition)
assert all(
    'orthodox_brotherhood_jurisdiction' not in options[key]
    for key in ('uniate_church.3.a', 'uniate_church.3.b')
)
target = named_block(opposition, 'random_owned_province')
assert 'religion = orthodox' in named_block(target, 'limit')
assert 'development = 12' in named_block(target, 'limit')
assert 'name = orthodox_brotherhood_jurisdiction duration = 3650' in normalized(target)
assert opposition.count('add_province_modifier') == 1
assert 'every_owned_province' not in opposition
assert 'spawn_rebels' not in opposition
assert 'orthodox_brotherhood_jurisdiction' not in refusal
jurisdiction = named_block(
    read('common/event_modifiers/uniate_church_modifiers.txt'),
    'orthodox_brotherhood_jurisdiction',
)
assert normalized(jurisdiction) == (
    'orthodox_brotherhood_jurisdiction = { local_unrest = 1 local_autonomy = 0.05 }'
)
assert 'orthodox_brotherhood_jurisdiction:0 "Brotherhood Jurisdiction Dispute"' in localisation
assert 'desc_orthodox_brotherhood_jurisdiction:0' in localisation
assert 'for ten years; no rebel army is raised.' in localisation
assert 'uniate_church.3.a:0 "Suppress the brotherhoods"' in localisation
assert 'uniate_church.3.b:0 "Negotiate coexistence"' in localisation
assert 'uniate_church.3.c:0 "Grant brotherhoods local autonomy"' in localisation
german = read('localisation/replace/RIP_shared_greek_catholic_content_l_german.yml')
for key, line in {
    'uniate_church.1.a': 'Die Bischöfe sollen mit Rom über die Kirchengemeinschaft verhandeln',
    'uniate_church.2.a': 'Die Union durch königlichen Erlass durchsetzen',
    'uniate_church.2.b': 'Den östlichen Ritus wahren und den Übergang aushandeln',
    'uniate_church.3.a': 'Die Bruderschaften unterdrücken',
    'uniate_church.3.b': 'Ein Auskommen aushandeln',
    'uniate_church.3.c': 'Den Bruderschaften örtliche Selbstverwaltung gewähren',
    'orthodox_brotherhood_jurisdiction': 'Streit um die Rechte der Bruderschaft',
}.items():
    assert f'{key}:0 "{line}"' in german, key
assert 'Die Einigung der Bischöfe regelte Kirchengemeinschaft und Hierarchie' in german
assert 'desc_orthodox_brotherhood_jurisdiction:0' in german
french = read('localisation/replace/RIP_shared_greek_catholic_content_l_french.yml')
for key, line in {
    'uniate_church.1.a': 'Laissons les évêques négocier la communion avec Rome',
    'uniate_church.2.a': "Imposons l'union par décret royal",
    'uniate_church.2.b': "Respectons le rite d'Orient et négocions la transition",
    'uniate_church.3.a': 'Supprimons les confréries',
    'uniate_church.3.b': 'Négocions la coexistence',
    'uniate_church.3.c': "Accordons l'autonomie locale aux confréries",
}.items():
    assert f'{key}:0 "{line}"' in french, key
assert "L'accord des évêques portait sur la communion et la hiérarchie" in french
assert 'orthodox_brotherhood_jurisdiction:0' in french
assert 'desc_orthodox_brotherhood_jurisdiction:0' in french
spanish = read('localisation/replace/RIP_shared_greek_catholic_content_l_spanish.yml')
for key, line in {
    'uniate_church.1.a': 'Que los obispos negocien la comunión con Roma',
    'uniate_church.2.a': 'Imponer la unión mediante decreto real',
    'uniate_church.2.b': 'Respetar el rito oriental y permitir una transición negociada',
    'uniate_church.3.a': 'Acabar con las cofradías',
    'uniate_church.3.b': 'Negociar la convivencia',
    'uniate_church.3.c': 'Conceder autonomía local a las cofradías',
    'orthodox_brotherhood_jurisdiction': 'Conflicto jurisdiccional en la Hermandad',
}.items():
    assert f'{key}:0 "{line}"' in spanish, key
assert 'El acuerdo de los obispos se refería a la comunión y a la jerarquía' in spanish
assert 'desc_orthodox_brotherhood_jurisdiction:0' in spanish
historical_docs = read('docs/CHURCH_REDESIGN_20260911.uk.md')
assert 'одна придатна' in historical_docs
assert 'на 10 років +1 місцевого' in historical_docs
assert 'не спавнить повстанців' in historical_docs
print('PASS: Brest refusal retains its 15-year diplomatic cost; the brotherhood-autonomy choice adds a 10-year local cost to one qualifying Orthodox province and raises no rebels')
