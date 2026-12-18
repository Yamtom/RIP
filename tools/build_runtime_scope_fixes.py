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
         '\t\t\t}\n\t\t\tadd_base_production = -1 ',
         'is_empty = no\n\t\t\t\tis_city = yes\n\t\t\t\ttrade_goods = coal\n'
         '\t\t\t\thas_manufactory_trigger = yes\n'
         '\t\t\t\tbase_production = 2\n\t\t\t}\n'
         '\t\t\t# Nested: an unowned province must never reach the owner check.\n'
         '\t\t\tif = {\n'
         '\t\t\t\tlimit = { owner = { exists = yes } }\n'
         '\t\t\t\towner = {\n'
         '\t\t\t\t\tif = {\n'
         '\t\t\t\t\t\tlimit = { economic_ideas = 3 }\n'
         '\t\t\t\t\t\tPREV = { add_base_production = -1 }\n'
         '\t\t\t\t\t}\n'
         '\t\t\t\t}\n'
         '\t\t\t}', 1),
        ('common/on_actions/00_on_actions.txt',
         'THIS = {\n\t\t\t\teconomic_ideas = 4 \n\t\t\t}\n\t\t}\n'
         '\t\tTHIS = { add_inflation = -0.05 }',
         'exists = yes\n\t\t}\n\t\tif = {\n\t\t\tlimit = { economic_ideas = 4 }\n'
         '\t\t\tadd_inflation = -0.05\n\t\t}', 1),
        ('common/on_actions/00_on_actions.txt',
         'owner = { NOT = { has_reform = jap_gokaido_reform } }',
         'NOT = { owner = { exists = yes has_reform = jap_gokaido_reform } }', 1),
        ('common/on_actions/00_on_actions.txt',
         'FROM = { has_reform = religious_permanent_revolution_reform }',
         'FROM = { exists = yes has_reform = religious_permanent_revolution_reform }', 1),
        ('common/on_actions/00_on_actions.txt',
         '\tset_age_passed_global_flag = yes\n'
         '\tremove_all_age_timed_modifiers = yes\n'
         '\tif = {\n\t\tlimit = {\n\t\t\tOR = {\n'
         '\t\t\t\thas_country_modifier = rise_of_the_ottomans\n'
         '\t\t\t\thas_country_modifier = zenith_of_the_ottomans\n'
         '\t\t\t\thas_country_modifier = twilight_of_the_ottomans\n'
         '\t\t\t\thas_country_modifier = decline_of_the_ottomans\n'
         '\t\t\t}\n\t\t}\n'
         '\t\tremove_country_modifier = rise_of_the_ottomans\n'
         '\t\tremove_country_modifier = zenith_of_the_ottomans\n'
         '\t\tremove_country_modifier = twilight_of_the_ottomans\n'
         '\t\tremove_country_modifier = decline_of_the_ottomans\n'
         '\t}\n'
         '\tif = {\n\t\tlimit = {\n'
         '\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\tcurrent_age = age_of_discovery\n'
         '\t\t}\n\t\tadd_country_modifier = {\n'
         '\t\t\tname = rise_of_the_ottomans\n'
         '\t\t\tduration = -1\n'
         '\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t}\n\t}\n'
         '\tif = {\n\t\tlimit = {\n'
         '\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\tcurrent_age = age_of_reformation\n'
         '\t\t}\n\t\tadd_country_modifier = {\n'
         '\t\t\tname = zenith_of_the_ottomans\n'
         '\t\t\tduration = -1\n'
         '\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t}\n\t}\n'
         '\tif = {\n\t\tlimit = {\n'
         '\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\tcurrent_age = age_of_absolutism\n'
         '\t\t}\n\t\tadd_country_modifier = {\n'
         '\t\t\tname = twilight_of_the_ottomans\n'
         '\t\t\tduration = -1\n'
         '\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t}\n\t}\n'
         '\tif = {\n\t\tlimit = {\n'
         '\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\tcurrent_age = age_of_revolutions\n'
         '\t\t}\n\t\tadd_country_modifier = {\n'
         '\t\t\tname = decline_of_the_ottomans\n'
         '\t\t\tduration = -1\n'
         '\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t}\n\t}\n'
         '\tif = {\n\t\tlimit = {\n'
         '\t\t\thas_country_flag = ITA_gain_100_splendor_flag\n'
         '\t\t\thas_dlc = "Mandate of Heaven"\n'
         '\t\t}\n\t\tadd_splendor = 100\n\t}',
         '\tset_age_passed_global_flag = yes\n'
         '\tif = {\n\t\tlimit = { exists = yes }\n'
         '\t\tremove_all_age_timed_modifiers = yes\n'
         '\t\tif = {\n\t\t\tlimit = {\n\t\t\t\tOR = {\n'
         '\t\t\t\t\thas_country_modifier = rise_of_the_ottomans\n'
         '\t\t\t\t\thas_country_modifier = zenith_of_the_ottomans\n'
         '\t\t\t\t\thas_country_modifier = twilight_of_the_ottomans\n'
         '\t\t\t\t\thas_country_modifier = decline_of_the_ottomans\n'
         '\t\t\t\t}\n\t\t\t}\n'
         '\t\t\tremove_country_modifier = rise_of_the_ottomans\n'
         '\t\t\tremove_country_modifier = zenith_of_the_ottomans\n'
         '\t\t\tremove_country_modifier = twilight_of_the_ottomans\n'
         '\t\t\tremove_country_modifier = decline_of_the_ottomans\n'
         '\t\t}\n'
         '\t\tif = {\n\t\t\tlimit = {\n'
         '\t\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\t\tcurrent_age = age_of_discovery\n'
         '\t\t\t}\n\t\t\tadd_country_modifier = {\n'
         '\t\t\t\tname = rise_of_the_ottomans\n'
         '\t\t\t\tduration = -1\n'
         '\t\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t\t}\n\t\t}\n'
         '\t\tif = {\n\t\t\tlimit = {\n'
         '\t\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\t\tcurrent_age = age_of_reformation\n'
         '\t\t\t}\n\t\t\tadd_country_modifier = {\n'
         '\t\t\t\tname = zenith_of_the_ottomans\n'
         '\t\t\t\tduration = -1\n'
         '\t\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t\t}\n\t\t}\n'
         '\t\tif = {\n\t\t\tlimit = {\n'
         '\t\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\t\tcurrent_age = age_of_absolutism\n'
         '\t\t\t}\n\t\t\tadd_country_modifier = {\n'
         '\t\t\t\tname = twilight_of_the_ottomans\n'
         '\t\t\t\tduration = -1\n'
         '\t\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t\t}\n\t\t}\n'
         '\t\tif = {\n\t\t\tlimit = {\n'
         '\t\t\t\thas_government_mechanic = ottoman_decadence_mechanic\n'
         '\t\t\t\tcurrent_age = age_of_revolutions\n'
         '\t\t\t}\n\t\t\tadd_country_modifier = {\n'
         '\t\t\t\tname = decline_of_the_ottomans\n'
         '\t\t\t\tduration = -1\n'
         '\t\t\t\tdesc = until_end_of_age_desc\n'
         '\t\t\t}\n\t\t}\n'
         '\t\tif = {\n\t\t\tlimit = {\n'
         '\t\t\t\thas_country_flag = ITA_gain_100_splendor_flag\n'
         '\t\t\t\thas_dlc = "Mandate of Heaven"\n'
         '\t\t\t}\n\t\t\tadd_splendor = 100\n\t\t}\n\t}', 1),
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
    claims_path = 'events/RandomEvents.txt'
    random_events = (game / claims_path).read_text(encoding='cp1252')
    start = random_events.index('\n\tid = 728\n')
    end = random_events.index('\n# Improve the Capital', start)
    event = random_events[start:end]
    # Apply exactly the same province rule when qualifying the event and
    # when picking the actual province. The rival iterator already has it.
    trigger_end = event.index('\n\timmediate = {')
    selection_start = event.index('\n\t\t\t\trandom_owned_province = {')
    candidates = [event[:trigger_end], event[selection_start:]]
    for index, indent in enumerate(('\t' * 4, '\t' * 6)):
        anchor = f'\n{indent}NOT = {{ is_core = ROOT }}\n'
        if candidates[index].count(anchor) != 1:
            raise ValueError('RandomEvents.728 candidate filters changed; re-audit vanilla')
        rule = (
            f'OR = {{\n{indent}\tis_capital = no\n'
            f'{indent}\towner = {{ NOT = {{ num_of_cities = 2 }} }}\n{indent}}}'
        )
        candidates[index] = candidates[index].replace(anchor, anchor + indent + rule + '\n', 1)
    event = candidates[0] + event[trigger_end:selection_start] + candidates[1]
    rival_anchor = '\n\t\t\trandom_rival_country = {\n\t\t\t\tlimit = {\n'
    if event.count(rival_anchor) != 1:
        raise ValueError('RandomEvents.728 rival selector changed; re-audit vanilla')
    event = event.replace(rival_anchor, rival_anchor + '\t\t\t\t\tis_neighbor_of = ROOT\n', 1)
    sources[claims_path] = random_events[:start] + event + random_events[end:]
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
