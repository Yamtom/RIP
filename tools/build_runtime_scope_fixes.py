"""Generate narrowly patched EU4 1.37 scope and decision overrides."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tests'))
from clausewitz_testlib import ROOT, vanilla_root


def outputs(game):
    replacements = (
        ('common/new_diplomatic_actions/00_diplomatic_actions.txt',
         'value = num_of_loans',
         'value = trigger_value:num_of_loans\n\t\t\t\twho = FROM', 2),
        ('common/on_actions/00_on_actions.txt',
         'trade_goods = coal \n\t\t\t\tFROM = { economic_ideas = 3 }\n'
         '\t\t\t\thas_manufactory_trigger = yes \n\t\t\t\tbase_production = 2\n'
         '\t\t\t}\n\t\t\tadd_base_production = -1 \n',
         'is_city = yes\n\t\t\t\ttrade_goods = coal\n'
         '\t\t\t\thas_manufactory_trigger = yes\n\t\t\t\tbase_production = 2\n'
         '\t\t\t}\n'
         '\t\t\t# Nested: an unowned province must never reach the owner check.\n'
         '\t\t\tif = {\n'
         '\t\t\t\tlimit = { owner = { exists = yes economic_ideas = 3 } }\n'
         '\t\t\t\tadd_base_production = -1\n'
         '\t\t\t}\n', 1),
        ('common/on_actions/00_on_actions.txt',
         'owner = { NOT = { has_reform = jap_gokaido_reform } }',
         'NOT = { owner = { exists = yes has_reform = jap_gokaido_reform } }', 1),
        ('common/on_actions/00_on_actions.txt',
         'FROM = { has_reform = religious_permanent_revolution_reform }',
         'FROM = { exists = yes has_reform = religious_permanent_revolution_reform }', 1),
        ('decisions/Russia.txt',
         '\t\t\tis_core = 33',
         '\t\t\tis_year = 1703\n\t\t\thas_institution = global_trade\n\t\t\tis_core = 33', 1),
    )
    sources = {}
    for path, old, new, expected in replacements:
        if path not in sources:
            sources[path] = (game / path).read_text(encoding='utf-8-sig')
        text = sources[path]
        count = text.count(old)
        if count != expected:
            raise ValueError(f'{path}: expected {expected} original patterns, found {count}; re-audit the installed game')
        sources[path] = text.replace(old, new)
    yield from sources.items()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    game = vanilla_root()
    if game is None:
        parser.error('Installed EU4 1.37 source is required')
    changed = []
    for relative, text in outputs(game):
        target = ROOT / relative
        if not target.exists() or target.read_text(encoding='utf-8') != text:
            changed.append(relative)
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(text.encode('utf-8'))
    print(('STALE' if args.check and changed else 'PASS') + f': runtime scope overrides; {len(changed)} changed')
    return int(args.check and bool(changed))


if __name__ == '__main__':
    raise SystemExit(main())
