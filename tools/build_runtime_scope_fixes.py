"""Minimal full-file vanilla overrides for EU4 1.37; --check never writes.

Keep the entire native files: on_actions are additive across distinct filenames.
Reject changed upstream patterns rather than silently generating an unpatched file.
"""
import argparse
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tests'))
from clausewitz_testlib import ROOT, vanilla_root


def outputs(game):
    path = 'common/new_diplomatic_actions/00_diplomatic_actions.txt'
    text = (game / path).read_text(encoding='utf-8-sig')
    old = 'value = num_of_loans'
    assert text.count(old) == 2, 'Re-audit native loan exports after game update'
    # SIZE_OF_LOANS concerns the recipient, just like its FROM loan trigger.
    text = text.replace(old, 'value = trigger_value:num_of_loans\n\t\t\t\twho = FROM')
    # NOT with multiple children is NOR; split without changing its truth table.
    text, count = re.subn(
        r'NOT = \{\s*is_rival = FROM\s*is_enemy = FROM\s*\}',
        'NOT = { is_rival = FROM }\\n\\t\\t\\t\\tNOT = { is_enemy = FROM }', text)
    assert count == 1, 'Re-audit native rival/enemy check'
    # Vanilla ships a commented-out demand_dummy/cancel_dummy template; keep the
    # override free of dead script and point to a live action instead.
    start = text.find('# Create new diplomatic actions like this.')
    end = text.find('\n\n# Sell indulgence', start)
    assert start >= 0 and end > start, 'Re-audit native diplomatic action template'
    template = text[start:end].split('\n')
    assert all(line.startswith('#') for line in template), 'Template now holds live script'
    assert '#demand_dummy = {' in template and '#cancel_dummy =  {' in template, 'Re-audit native template'
    text = text[:start] + (
        '# EU4 1.37.5 ships a commented-out demand_dummy/cancel_dummy template here; RIP drops it.\n'
        '# For the syntax of a scripted action, see any live action below, such as sell_indulgence.'
    ) + text[end:]
    # Terse vanilla notes on icon frames nobody uses; say what they mean.
    for number, tail in (('4', '.'), ('33', ''), ('43', '')):
        note = f'	# {number} is currently unused{tail}'
        assert text.count(note) == 1, 'Re-audit native unused alert_index notes'
        text = text.replace(
            note, f'	# alert_index {number} is unused in vanilla EU4 1.37.5: no static action takes that icon frame.')
    yield path, text

    path = 'common/on_actions/00_on_actions.txt'
    text = (game / path).read_text(encoding='utf-8-sig')
    old = 'FROM = { economic_ideas = 3 }'
    assert text.count(old) == 1, 'Re-audit native trade-good hook after game update'
    # Trade-good setup may have no originating country; use the province owner.
    text = text.replace(old, 'owner = { economic_ideas = 3 }')
    # Preserve the clean separator at the relocated UZH hook.
    text = text.replace('\n\t\n\tFROM = { country_event = { id = flavor_cri.6 } }',
                        '\n\n\tFROM = { country_event = { id = flavor_cri.6 } }')
    # The NOTE above this line already says the privilege agenda moved to an event;
    # drop the commented-out call it used to make.
    dead = '\t#on_bi_yearly_pulse_estate_privileges_effect = yes\n'
    assert text.count(dead) == 1, 'Re-audit native estate-privilege pulse note'
    text = text.replace(dead, '')
    # Vanilla scope notes written as bare assignments read like dead script; say
    # in words which scope is which (old line, new line, expected count).
    scope_notes = (
        ('# THIS = Colony, ROOT = Colony, FROM = Home province',
         '# Scopes: THIS and ROOT are the colony; FROM is its home province.', 1),
        ('# this = country',
         '# Scope: THIS is the country the on_action fires for.', 8),
        ("##scope = colony province, FROM = owner country or province if there's a minority expulsion source, fires when the colony is created",
         '# Fires when the colony is created. Scopes: THIS is the colony province; FROM is the owner country,\n'
         '# or a province when a minority expulsion is the source.', 1),
        ("##scope = colony province, FROM = owner country or province if there's a minority expulsion source",
         '# Scopes: THIS is the colony province; FROM is the owner country,\n'
         '# or a province when a minority expulsion is the source.', 1),
        ('# root = location, from = country doing it',
         '# Scopes: ROOT is the location; FROM is the country doing it.', 4),
        ('# ROOT = The winning country',
         '# Scope: ROOT is the winning country.', 1),
        ('# FROM = The loosing country',
         '# Scope: FROM is the losing country.', 1),
        ('# THIS = Raiding country, FROM = Sea province',
         '# Scopes: THIS is the raiding country; FROM is the sea province.', 1),
        ('# ROOT = Tag that captured the flagship, FROM = Tag that lost the flagship',
         '# Scopes: ROOT is the tag that captured the flagship; FROM is the tag that lost it.', 1),
        ('# ROOT = Tag that destroyed the flagship, FROM = Tag that lost the flagship',
         '# Scopes: ROOT is the tag that destroyed the flagship; FROM is the tag that lost it.', 1),
        ('# this = Released country, FROM = Releasing country',
         '# Scopes: THIS is the released country; FROM is the releasing country.', 1),
        ('# ROOT = province, FROM = country',
         '# Scopes: ROOT is the province; FROM is the country.', 1),
    )
    for old, new, expected in scope_notes:
        # Whole-line match, so the longer ##scope line is not caught by the shorter one;
        # the indent is kept because some notes sit inside an on_action block.
        pattern = re.compile('^([ \t]*)' + re.escape(old) + '$', re.M)
        text, count = pattern.subn(lambda m: m.group(1) + new, text)
        assert count == expected, f'Re-audit native scope note {old!r}: {count}'
    # Bare scope and weight notes that only restate the neighbouring code (and the
    # tail of a commented-out block) carry no information; drop the whole line.
    drop_notes = (
        ('# root = winning country, from = loser country', 4),
        ('# root = loser country, from = winner country', 2),
        ('# root = location, from = loser country', 1),
        ('# root = winning country, from = location', 1),
        ('# root = losing country, from = location', 1),
        ('#}', 1),
        ('#10 = china_events.55 (triggers via neighbors)', 1),
        ('#100 = random_event.1', 1),
        ('#100 = cossack_estate_events.2 (triggers in neighbor country)', 1),
        ('#100 = propagate_religion_events.11 #Province event', 1),
        ('# FROM = The previous owner.', 1),
        ('#FROM = country pillaged, ROOT = country doing the pillaging', 1),
        ("#FROM = country dev was transferred from, ROOT = country doing the transferring. It is triggered by normal concentrate too though FROM isn't set in that case", 1),
        ('#FROM = overlord, ROOT - colony', 1),
        ('#scope = new country, FROM = parent country', 1),
        ('#ROOT = converted country, FROM = country which force converts ROOT, on_action gets called on Force religion peace and Enforce Religion subject interaction', 1),
        ('#ROOT = new capital province, FROM = old capital', 1),
        ('#ROOT = province that was expanded in, FROM = country that did it', 1),
        ('#ROOT = province that was centralized in', 1),
        ('#ROOT = country', 2),
    )
    for note, expected in drop_notes:
        pattern = re.compile('^[ \t]*' + re.escape(note) + '[ \t]*\n', re.M)
        text, count = pattern.subn('', text)
        assert count == expected, f'Re-audit dropped native note {note!r}: {count}'
    # Native exploit hooks accidentally close the if before its effect.
    pattern = (
        r'(?P<i>[ \t]*)if = \{\s*limit = \{\s*'
        r'has_province_modifier = estate_burghers_hungarian_royal_city_modifier\s*'
        r'NOT = \{ development = 20 \}\s*\}\s*\}\s*'
        r'remove_province_modifier = estate_burghers_hungarian_royal_city_modifier')
    def city_gate(match):
        return (
            '\tif = {\n\t\tlimit = {\n'
            '\t\t\thas_province_modifier = estate_burghers_hungarian_royal_city_modifier\n'
            '\t\t\tNOT = { development = 20 }\n\t\t}\n'
            '\t\tremove_province_modifier = estate_burghers_hungarian_royal_city_modifier\n\t}')
    text, count = re.subn(pattern, city_gate, text)
    assert count == 3, 'Re-audit native development-exploitation hooks'
    # Preserve NOR semantics, including the nested owner/province scopes.
    pattern = (
        r'NOT = \{\s*owner = \{\s*'
        r'has_estate_privilege = estate_nobles_vegvar_system\s*\}\s*'
        r'has_fort_building_trigger = yes\s*'
        r'any_neighbor_province = \{\s*NOT = \{ owned_by = ROOT \}\s*\}\s*\}')
    replacement = (
        'NOT = { owner = { has_estate_privilege = estate_nobles_vegvar_system } }\n'
        '\t\t\tNOT = { has_fort_building_trigger = yes }\n'
        '\t\t\tNOT = { any_neighbor_province = { NOT = { owned_by = ROOT } } }')
    text, count = re.subn(pattern, lambda _: replacement, text)
    assert count == 2, 'Re-audit native Vegvar checks'
    yield path, text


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
                target.write_text(text, encoding='utf-8', newline='\n')
    print(('STALE' if args.check and changed else 'PASS') + ': runtime scope overrides; ' + str(len(changed)) + ' changed')
    return int(args.check and bool(changed))


if __name__ == '__main__':
    raise SystemExit(main())
