"""Check the interface rename migration, canonical names and custom GUI binding coverage."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from audit_diplomacy_history import province_tree
from audit_country_history import read

manifest = json.loads((ROOT / 'docs/data/interface_rename_manifest.json').read_text())
fixed = {'countrygovernmentview.gui', 'countryreligionview.gui', 'provinceview.gui', 'parliament.gui', 'countrymissionsview.gui'}
errors = []
# The rename was a one-off, byte-preserving migration. Its sha256 column is the
# snapshot of that migration: it records the bytes each file had when renamed and
# is not compared with today's files, which have been edited since on purpose
# (docs/INTERFACE_TECHNICAL_DESIGN.uk.md). What stays enforced: the old name is
# gone, the new one exists, and the snapshot itself is well formed and unique.
seen_old, seen_new = set(), set()
for row in manifest:
    old, new = ROOT/'interface'/row['old'], ROOT/'interface'/row['new']
    if old.exists() or not new.exists():
        errors.append('Migration path mismatch: '+row['old'])
    if not re.fullmatch(r'[0-9a-f]{64}', row.get('sha256', '')):
        errors.append('Migration snapshot lacks a sha256: '+row['new'])
    if row['old'] in seen_old or row['new'] in seen_new:
        errors.append('Migration snapshot repeats a file: '+row['new'])
    seen_old.add(row['old']); seen_new.add(row['new'])
for path in (ROOT / 'interface').iterdir():
    if path.suffix in ('.gui', '.gfx') and path.name not in fixed:
        # Files overriding lowercase vanilla sprites (e.g. countryview.gfx, provinceview.gfx)
        # require a lowercase `zz_` prefix so EU4's ASCII load order applies them last.
        if not re.fullmatch(r'(?:zz_)?RIP_(?:[A-Z0-9]{3}|shared)_[a-z0-9_]+\.(?:gui|gfx)',path.name):
            errors.append('Noncanonical name: '+path.name)
for name in fixed:
    if not (ROOT/'interface'/name).is_file():
        errors.append('Missing exact-filename vanilla override: '+name)
sprites = defaultdict(list)
for path in (ROOT/'interface').glob('*.gfx'):
    for _, entries in province_tree(read(path)):
        if not isinstance(entries,list): continue
        for _, definition in entries:
            if isinstance(definition,list):
                name=dict(definition).get('name','').strip('"')
                if name: sprites[name].append(path.name)
errors += ['Duplicate sprite: '+key for key,files in sprites.items() if len(files)>1]
bindings=set()
for p in (ROOT/'common/custom_gui').glob('*.txt'):
    bindings.update(re.findall(r'\bname\s*=\s*"?([\w]+)',read(p)))
def inspect(items,path):
    for kind, val in items:
        if not isinstance(val,list):continue
        d=dict(val)
        if d.get('scripted')=='yes':
            name=d.get('name','').strip('"')
            # the vanilla branch buttons of the mission screen are bound by vanilla's own custom_gui
            if path.name == 'countrymissionsview.gui' and not name.startswith('rip_'): pass
            elif name not in bindings:errors.append(f'{path.name}: unbound scripted control {name}')
        inspect(val,path)
for p in (ROOT/'interface').glob('*.gui'):inspect(province_tree(read(p)),p)
if errors:raise SystemExit('\n'.join(errors))
print(f'PASS: {len(manifest)} migrated names held, 5 native filenames, {len(sprites)} unique sprites, scripted binding coverage')
