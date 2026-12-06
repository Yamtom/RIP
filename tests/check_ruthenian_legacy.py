"""Check the archived 32-mission donor, its dependencies and its geography."""
from pathlib import Path
import re
import sys

from clausewitz_testlib import (
    ROOT, _mask_comments_and_strings, keyed_blocks, named_block, normalized, vanilla_root,
)

sys.path.insert(0, str(ROOT / 'tools'))
from build_ruthenian_legacy_localisation import MISSIONS, render

VANILLA = vanilla_root()
if not VANILLA:
    print('SKIP: the archived donor missions are checked against the installed game')
    sys.exit(0)


def read(path):
    return path.read_text(encoding='utf-8-sig', errors='replace')


def source(directory, suffix):
    return '\n'.join(read(p) for base in (VANILLA, ROOT)
                     for p in (base / directory).glob('*' + suffix))


s = read(ROOT / 'tests/dev_tools/donor_missions/Ruthenian_Missions.txt')
assert all(not line.strip() or line.startswith('#') for line in s.splitlines()), 'donor tree must stay disabled'
assert '# BEGIN DONOR SOURCE\n' in s, 'missing donor exception marker'
s = s.split('# BEGIN DONOR SOURCE\n', 1)[1]
s = '\n'.join(line[2:] if line.startswith('# ') else '' for line in s.splitlines())
mission_ids = set(re.findall(r'(?m)^\s*(ukr_(?!missions_)\w+)\s*=\s*\{', s))
assert len(mission_ids) == 32 and mission_ids == set(MISSIONS), mission_ids ^ set(MISSIONS)
for dependencies in re.findall(r'required_missions\s*=\s*\{([^}]+)\}', s):
    assert set(dependencies.split()) <= mission_ids, dependencies
pending = {}
for mission in mission_ids:
    body = named_block(s, mission)
    dependencies = re.search(r'required_missions\s*=\s*\{([^}]*)\}', body)
    pending[mission] = set(dependencies[1].split())
resolved = set()
while pending:
    available = {key for key, dependencies in pending.items() if dependencies <= resolved}
    assert available, ('mission dependency cycle', pending)
    resolved.update(available)
    pending = {key: dependencies for key, dependencies in pending.items() if key not in available}

for language in ('english', 'french', 'german', 'spanish'):
    path = ROOT / 'localisation' / f'RIP_shared_ruthenian_legacy_missions_l_{language}.yml'
    assert path.read_bytes() == render(language), path
    new_keys = set(re.findall(r'^ (\S+):', render(language).decode('utf-8'), re.M))
    for other in (ROOT / 'localisation').rglob(f'*_l_{language}.yml'):
        if other != path:
            keys = set(re.findall(r'^\s*(\S+):\d*\s', read(other), re.M))
            assert not new_keys.intersection(keys), (other, new_keys.intersection(keys))

# The disabled donor reserves no rows. Active trees may reuse its coordinates,
# but their ports have their own IDs so they cannot activate a donor mission.
positions = {int(x) for x in re.findall(r'\bposition\s*=\s*(\d+)', s)}
assert positions == set(range(24, 32))
for path in (ROOT / 'missions').glob('*.txt'):
    if path.name != 'Ruthenian_Missions.txt':
        active = _mask_comments_and_strings(read(path))
        definitions = set(re.findall(r'(?m)^\s*(\w+)\s*=\s*\{', active))
        assert not mission_ids.intersection(definitions), (path, mission_ids.intersection(definitions))

gfx = source('interface', '.gfx')
assert 'name = "DIPLOMACY_eventPicture"' in gfx
for icon in set(re.findall(r'\bicon\s*=\s*(\w+)', s)):
    definition = re.search(r'name\s*=\s*"' + re.escape(icon) + r'"\s+texturefile\s*=\s*"([^"]+)"', gfx)
    assert definition, ('missing icon', icon)
    relative = definition[1].replace('\\', '/').replace('//', '/')
    assert any((base / relative).exists() for base in (ROOT, VANILLA)), relative
for icon in ('petro_mohyla', 'mission_ukr_magdeburg_laws'):
    assert (ROOT / 'gfx/interface/missions' / (icon + '.dds')).read_bytes().startswith(b'DDS ')

events = source('events', '.txt')
calls = set(re.findall(r'country_event\s*=\s*\{\s*id\s*=\s*(\S+)', s))
assert calls == {f'flavor_ukr_legacy_of_rus.{n}' for n in range(1, 5)}
retained = 'flavor_ukr_legacy_of_rus.3'
live_source = read(ROOT / 'events/RIP_shared_ruthenian_LegacyOfRus.txt')
archive_source = read(ROOT / 'tests/dev_tools/archived_events/RIP_shared_ruthenian_LegacyOfRus.txt')
for event in calls:
    pattern = r'(?m)^\s*id\s*=\s*' + re.escape(event) + r'\s*$'
    assert len(re.findall(pattern, events)) == (1 if event == retained else 0), event
    body = live_source if event == retained else archive_source
    assert len(re.findall(pattern, body)) == 1, event
    assert f'{event}.t' in body and f'{event}.d' in body

restore = named_block(read(ROOT / 'missions/Kyiv_Shared_Missions.txt'), 'KIE_restore_kyiv')
interior = named_block(restore, 'effect')
assert re.search(
    r'west_dniepr_area\s*=\s*\{\s*type = all\s+owned_by = ROOT\s*\}'
    r'\s*\}\s*country_event\s*=\s*\{\s*id = flavor_ukr_legacy_of_rus\.3\s*\}',
    interior,
)
assert 'fire_only_once = yes' in live_source

modifiers = source('common/event_modifiers', '.txt')
for modifier in re.findall(r'add_(?:country|province)_modifier\s*=\s*\{\s*name\s*=\s*"?(\w+)', s):
    assert re.search(r'(?m)^\s*' + re.escape(modifier) + r'\s*=\s*\{', modifiers), modifier
opinions = source('common/opinion_modifiers', '.txt')
assert re.search(r'(?m)^ruthenian_swedish_alliance\s*=', opinions)

# These are province identities, not random_list weights (10, 40 and 50).
expected = {
    149: 'Edirne', 151: 'Constantinople', 162: 'Zemplen', 260: 'Lublin',
    275: 'Polotsk', 280: 'Kiev', 282: 'Yedisan', 283: 'Zaporozhia',
    284: 'Crimea', 285: 'Kaffa', 286: 'Azow', 287: 'Kouban',
    289: 'Chernigov', 290: 'Poltava', 295: 'Moskva', 310: 'Novgorod',
    1945: 'Novgorod-Seversky', 1952: 'Maramaros', 1974: 'Yedishkul',
    2406: 'Ingil', 2407: 'Pereyaslav', 2410: 'Theodoro', 2411: 'Mansur',
    2412: 'Kyzyl-Yar', 2447: 'Mantrega', 2959: 'Tarnow', 2960: 'Sadecki',
    2962: 'Rowne', 4244: 'Starodub', 4543: 'Rylsk', 4705: 'Gumulcine',
    4706: 'Tolcu', 4779: 'Gallipoli',
}
masked = _mask_comments_and_strings(s)
used = {int(a or b) for a, b in re.findall(r'(?m)^\s*(\d+)\s*=\s*\{|province_id\s*=\s*(\d+)', masked)} - {10, 40, 50}
assert used == set(expected), used ^ set(expected)
guarded_claims = 0
for province, name in expected.items():
    assert (VANILLA / 'history/provinces' / f'{province} - {name}.txt').exists(), (province, name)
    # EU4 1.37.5 rejects a bare limit inside a fixed province scope.
    for _, block in keyed_blocks(masked, str(province)):
        if 'add_permanent_claim' in block:
            assert (
                'if = { limit = { NOT = { is_core = ROOT } NOT = { is_permanent_claim = ROOT } } '
                'add_permanent_claim = ROOT }'
            ) in normalized(block), (province, block)
            guarded_claims += 1
assert guarded_claims == 25, guarded_claims
for suffix, filename in (('_area', 'area.txt'), ('_region', 'region.txt')):
    path = ROOT / 'map' / filename
    geography = read(path if path.exists() else VANILLA / 'map' / filename)
    for key in set(re.findall(r'\b\w+' + suffix + r'\b', s)):
        assert re.search(r'(?m)^\s*' + key + r'\s*=', geography), key

for mission in ('ukr_barocco', 'ukr_second_jerusalem'):
    assert 'has_great_project' not in named_block(s, mission)
assert 'OR = { owned_by = MOS owned_by = RUS }' in named_block(s, 'ukr_defeat_muscowy')
assert 'rename_capital = "Samar"' not in s  # 2411 is Mansur in Crimea, not Samar.
sloboda = named_block(s, 'ukr_sloboda_ukraine')
assert '4543 = {' in sloboda and 'province_id = 4543' in sloboda
assert '2411' not in sloboda  # Mansur is unrelated to the Sloboda frontier.
print(f'PASS: 32 missions, {len(expected)} province IDs, 4 events, icons, rewards and four language files')
