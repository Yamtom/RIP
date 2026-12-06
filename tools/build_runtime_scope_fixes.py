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
    # Explain each selected donor line in place so comment references keep their positions.
    template_notes = {
        69: ("#\trequire_acceptance = yes # Whether the recipient gets an option to decline", "# The example gives the recipient a choice to accept or decline."),
        71: ("#\tis_visible = {", "# Visibility conditions determine whether the actor can see the example action."),
        72: ("#\t\talways = no ############################ Remove this line to unleash the magic ########################################", "# The example visibility gate always fails, keeping this demonstration out of the diplomatic menu."),
        73: ("#\t\treligion_group = christian", "# The example also restricts the actor to the Christian religion group."),
        74: ("#\t\tis_subject = no", "# The actor must be independent to satisfy this example visibility condition."),
        75: ("#\t\tFROM = {", "# The recipient scope begins here for the subject status check."),
        76: ("#\t\t\tis_subject = no", "# The example requires the recipient to be independent as well."),
        77: ("#\t\t}", "# The recipient independence check ends before actor visibility is completed."),
        78: ("#\t}", "# All visibility conditions belong to the same example action."),
        79: ("#\tis_allowed = {", "# Eligibility conditions are evaluated when the actor attempts this example action."),
        80: ("#\t\tvariable_arithmetic_trigger = {", "# The age comparison uses a variable arithmetic trigger for both countries."),
        81: ("#\t\t\tcustom_tooltip = HAS_OLDER_RULER_THAN_THEIR_HEIR", "# The age comparison supplies a tooltip explaining the ruler and heir condition."),
        82: ("#\t\t\texport_to_variable = { # All export to variable will happen first. Then the other effects and triggers will be executed/evaluated in order", "# Age exports are collected before the remaining arithmetic conditions are evaluated."),
        83: ("#\t\t\t\tvariable_name = my_age", "# The actor ruler age is stored under the local variable named my age."),
        84: ("#\t\t\t\tvalue = trigger_value:ruler_age", "# The actor ruler age comes from the corresponding numeric trigger value."),
        85: ("#\t\t\t}", "# The first export finishes after selecting the actor ruler age."),
        86: ("#\t\t\texport_to_variable = {", "# A second export collects the heir age from the recipient."),
        87: ("#\t\t\t\tvariable_name = their_age", "# The recipient heir age is stored under the local variable named their age."),
        88: ("#\t\t\t\tvalue = trigger_value:heir_age", "# The heir age export reads the corresponding numeric trigger value."),
        89: ("#\t\t\t\twho = FROM", "# This export changes its source scope to the diplomatic recipient."),
        90: ("#\t\t\t}", "# The second export ends after reading the recipient heir age."),
        91: ("#\t\t\truler_age = 0 # This is a normal trigger.", "# The example also evaluates the actor ruler age as a regular trigger."),
        92: ("#\t\t\tFROM = {", "# The recipient scope is entered again for a regular heir age check."),
        93: ("#\t\t\t\their_age = 0 # This is a normal trigger too.", "# The example evaluates the recipient heir age as a regular trigger."),
        94: ("#\t\t\t}", "# The regular heir age check completes inside the recipient scope."),
        95: ("#\t\t\tcheck_variable = { # This trigger is only allowed inside a variable_arithmetic_trigger.", "# The two exported ages are compared inside the variable arithmetic trigger."),
        96: ("#\t\t\t\twhich = my_age", "# The first comparison operand is the actor ruler age stored earlier."),
        97: ("#\t\t\t\twhich = their_age", "# The second comparison operand is the recipient heir age stored earlier."),
        98: ("#\t\t\t}", "# The age comparison ends after specifying both exported operands."),
        99: ("#\t\t}", "# The arithmetic trigger finishes before the actor religion check."),
        100: ("#\t\treligion = catholic", "# The example eligibility gate additionally requires a Catholic actor."),
        101: ("#\t}", "# Eligibility ends after the age comparison and actor religion check."),
        102: ("#\ton_accept = {", "# The example acceptance effect begins with trust and subject changes."),
        103: ("#\t\tadd_trust = {", "# The acceptance example first specifies a trust adjustment between the countries."),
        104: ("#\t\t\twho = FROM", "# The recipient is the other country in this trust adjustment."),
        105: ("#\t\t\tvalue = 20", "# Acceptance raises trust by twenty points in the example."),
        106: ("#\t\t\tmutual = yes", "# The trust increase applies in both directions between actor and recipient."),
        107: ("#\t\t}", "# The trust adjustment ends before the example subject creation effect."),
        108: ("#\t\tcreate_subject = {", "# The example then describes creating a subject relationship for the recipient."),
        109: ("#\t\t\tsubject_type = dummy", "# The example subject type is named dummy in the donor template."),
        110: ("#\t\t\tsubject = FROM", "# The diplomatic recipient is selected as the subject in that template."),
        111: ("#\t\t}", "# The subject creation example ends after selecting type and recipient."),
        112: ("#\t}", "# The acceptance example ends after the trust and subject changes."),
        114: ("#\t{", "# The decline example contains a trust penalty against the recipient."),
        115: ("#\t\tadd_trust = {", "# The decline trust adjustment begins inside the example rejection effect."),
        116: ("#\t\t\twho = FROM", "# The diplomatic recipient is selected for the rejection trust penalty."),
        117: ("#\t\t\tvalue = -100", "# Rejection subtracts one hundred trust points in the example."),
        118: ("#\t\t\tmutual = no", "# The rejection trust change applies in only one direction."),
        119: ("#\t\t}", "# The rejection trust adjustment ends after specifying its direction."),
        120: ("#\t}", "# The example rejection effect finishes after the trust penalty."),
        122: ("#\tai_acceptance = { # This works similarly to variable_arithmetic_trigger, but does not support triggers generally. Instead, \"limit\" will be evaluated first and the rest ignored if it isn't passed.", "# AI acceptance entries evaluate their limits before calculating each contribution."),
        123: ("#\t\tadd_entry = {", "# The first acceptance entry calculates a trust contribution for Catholics."),
        124: ("#\t\t\tname = TRUST", "# The first acceptance entry labels its contribution as trust."),
        125: ("#\t\t\tlimit = { religion = catholic }", "# This acceptance contribution requires the current country to be Catholic."),
        126: ("#\t\t\texport_to_variable = {", "# The first acceptance entry begins by exporting a trust value."),
        127: ("#\t\t\t\tvariable_name = ai_value # Each \"add_entry\" must create one variable called \"ai_value\", the value of which will be extracted after executing all effects", "# Each acceptance entry must supply its final contribution through the AI value variable."),
        128: ("#\t\t\t\tvalue = trust", "# The first acceptance export reads trust between the selected countries."),
        129: ("#\t\t\t\twho = FROM", "# The first trust export selects the recipient as its source country."),
        130: ("#\t\t\t\twith = THIS", "# The first trust export measures the relationship with the current country."),
        131: ("#\t\t\t}", "# The first trust export completes before applying its arithmetic adjustments."),
        132: ("#\t\t\tsubtract_variable = { which = ai_value value = 50 }", "# The Catholic trust contribution subtracts fifty points from exported trust."),
        133: ("#\t\t\tmultiply_variable = { which = ai_value value = 2 }", "# The Catholic trust contribution then doubles the remaining value."),
        134: ("#\t\t}", "# The Catholic acceptance entry ends after scaling its trust contribution."),
        135: ("#\t\tadd_entry = {", "# A second acceptance entry handles the alternative religious condition."),
        136: ("#\t\t\tname = TRUST", "# The second acceptance entry also labels its contribution as trust."),
        137: ("#\t\t\tlimit = { NOT = { religion = catholic } }", "# The second entry applies when the current country is outside Catholicism."),
        138: ("#\t\t\texport_to_variable = {", "# The second acceptance entry begins by exporting its trust value."),
        139: ("#\t\t\t\tvariable_name = ai_value", "# The second entry stores exported trust in the AI value variable."),
        140: ("#\t\t\t\tvalue = trust", "# The second acceptance export reads trust between its selected countries."),
        141: ("#\t\t\t\twho = FROM", "# The second trust export selects the recipient as its source country."),
        142: ("#\t\t\t\twith = THIS", "# The second trust export measures trust toward the current country."),
        143: ("#\t\t\t}", "# The second trust export finishes before the defender bonus calculation."),
        144: ("#\t\t\texport_to_variable = {", "# An additional export reads whether the current country defends the faith."),
        145: ("#\t\t\t\tvariable_name = is_defender", "# The defender status is stored in a separate local arithmetic variable."),
        146: ("#\t\t\t\tvalue = trigger_value:is_defender_of_faith # This sets is_defender to either 0.0 or 1.0", "# The faith defender trigger exports one for true and zero for false."),
        147: ("#\t\t\t}", "# The defender status export completes before its bonus is scaled."),
        148: ("#\t\t\tmultiply_variable = {", "# The example scales the exported defender status into an acceptance bonus."),
        149: ("#\t\t\t\twhich = is_defender", "# The defender status variable is selected for this multiplication."),
        150: ("#\t\t\t\tvalue = 10", "# Multiplying defender status by ten produces a ten point bonus when true."),
        151: ("#\t\t\t}", "# The defender bonus multiplication ends before adding it to trust."),
        152: ("#\t\t\tchange_variable = {", "# The second entry adds the calculated defender bonus to its contribution."),
        153: ("#\t\t\t\twhich = ai_value", "# The AI value variable receives the defender status bonus."),
        154: ("#\t\t\t\twhich = is_defender # This adds 10 to ai_value if you are defender of faith", "# The scaled defender status provides the amount added to the contribution."),
        155: ("#\t\t\t}", "# The bonus addition finishes before the second trust subtraction."),
        156: ("#\t\t\tsubtract_variable = { which = ai_value value = 50 }", "# The second trust contribution subtracts fifty after adding the defender bonus."),
        157: ("#\t\t}", "# The alternative religion trust entry ends after that final subtraction."),
        158: ("#\t\tadd_entry = {", "# A third acceptance entry calculates the recipient opinion contribution."),
        159: ("#\t\t\tname = OPINION", "# The third acceptance entry labels its contribution as opinion."),
        160: ("#\t\t\texport_to_variable = {", "# The opinion contribution begins by exporting the current relationship value."),
        161: ("#\t\t\t\tvariable_name = ai_value", "# The third entry stores opinion in the AI value variable."),
        162: ("#\t\t\t\tvalue = opinion", "# This export reads opinion between the selected source and target countries."),
        163: ("#\t\t\t\twho = FROM", "# The opinion export selects the recipient as its source country."),
        164: ("#\t\t\t\twith = THIS", "# The opinion export measures the relationship with the current country."),
        165: ("#\t\t\t}", "# The opinion export ends before its contribution is scaled."),
        166: ("#\t\t\tdivide_variable = { which = ai_value value = 4 }", "# Dividing the exported opinion by four gives its acceptance contribution."),
        167: ("#\t\t}", "# The opinion acceptance entry ends after scaling its exported value."),
        168: ("#\t}", "# The example acceptance calculation finishes after its three separate contributions."),
        170: ("#\tai_will_do = { # this is a trigger", "# The AI willingness block acts as a trigger for proposing the example action."),
        171: ("#\t\thas_opinion_modifier = {", "# The AI trigger checks whether the actor holds an opinion modifier."),
        172: ("#\t\t\tmodifier = insulted", "# The example AI check looks specifically for the insulted opinion modifier."),
        173: ("#\t\t\twho = FROM", "# The opinion modifier check targets the diplomatic recipient country."),
        174: ("#\t\t}", "# The insulted opinion modifier check finishes inside the AI trigger block."),
        175: ("#\t}", "# The AI willingness trigger closes after checking the insulted modifier."),
        176: ("#}", "# The primary example diplomatic action definition closes at this line."),
        178: ("#cancel_dummy =  {", "# A paired example action shows how to cancel the demonstration subject relation."),
        179: ("#\tcategory = influence", "# The cancel example is placed under the influence diplomatic category."),
        180: ("#\trequire_acceptance = no", "# Cancelling the example relation takes effect immediately without recipient acceptance."),
        181: ("#\tis_visible = {", "# Visibility for the cancel example checks the current subject relationship."),
        182: ("#\t\toverlord_of = FROM", "# The actor must be the overlord of the target country to see this action."),
        183: ("#\t\tFROM = {", "# Visibility then switches scope to the diplomatic recipient country."),
        184: ("#\t\t\tis_subject_of_type = dummy", "# The recipient must hold the demonstration subject type named dummy."),
        185: ("#\t\t}", "# The recipient subject type check closes inside the visibility block."),
        186: ("#\t}", "# Visibility for the cancel example finishes after confirming the subject type."),
        187: ("#\tis_allowed = {", "# Eligibility for the cancel example verifies an opinion prerequisite."),
        188: ("#\t\treverse_has_opinion_modifier = {", "# The eligibility block checks whether the recipient holds a reverse opinion modifier."),
        189: ("#\t\t\tmodifier = insulted", "# The cancel example requires the insulted opinion modifier on the target."),
        190: ("#\t\t\twho = FROM", "# The reverse opinion check evaluates the relationship against the recipient."),
        191: ("#\t\t}", "# The reverse opinion modifier check ends inside the eligibility block."),
        192: ("#\t}", "# Eligibility for the cancel example finishes after the insult prerequisite."),
        193: ("#\ton_accept = {", "# Executing the cancel example adjusts trust and releases the subject."),
        194: ("#\t\tadd_trust = {", "# The cancel effect starts by applying a mutual trust penalty."),
        195: ("#\t\t\twho = FROM", "# The trust penalty targets the diplomatic recipient of the cancellation."),
        196: ("#\t\t\tvalue = -100", "# Cancelling the relation subtracts one hundred trust points in this example."),
        197: ("#\t\t\tmutual = yes", "# The mutual flag applies that trust penalty to both countries."),
        198: ("#\t\t}", "# The cancellation trust penalty block finishes before releasing the subject."),
        199: ("#\t\tFROM = {", "# The cancel effect next switches scope to the subject country."),
        200: ("#\t\t\tgrant_independence = yes", "# The recipient is granted independence inside the cancellation effect."),
        201: ("#\t\t}", "# The recipient independence block closes inside the cancellation effect."),
        202: ("#\t}", "# The cancel example effect block ends after granting independence."),
        203: ("#\tai_will_do = {", "# The cancel example defines an AI willingness trigger block."),
        204: ("#\t\talways = no", "# Setting always to no keeps the AI from invoking the cancel example."),
        205: ("#\t}", "# The AI willingness block for the cancel example closes here."),
        206: ("#}", "# The paired cancel example diplomatic action definition ends at this line."),
    }
    template_lines = text.splitlines(keepends=True)
    for number, (original, note) in template_notes.items():
        assert template_lines[number - 1].rstrip('\n') == original, f'Re-audit donor template line {number}'
        template_lines[number - 1] = note + '\n'
    text = ''.join(template_lines)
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
    siege_scope_notes = {
        '# root = location, from = losing country\non_siege_won_province =':
            '# ROOT is the besieged province and FROM is the country that lost the siege.\non_siege_won_province =',
        '# root = location, from = winning country\non_siege_lost_province =':
            '# ROOT is the besieged province and FROM is the country that won the siege.\non_siege_lost_province =',
        '# root = location, from = country that abandons colony\n# Fired right before':
            '# ROOT is the colony province and FROM is the country abandoning it.\n# Fired right before',
        '# root = location, from = country that owns it\n# Fired right after':
            '# ROOT is the project province and FROM is its owning country.\n# Fired right after',
        '#ROOT = province\non_adm_exploited =':
            '# ROOT is the province whose tax development is being exploited.\non_adm_exploited =',
    }
    for original, note in siege_scope_notes.items():
        assert text.count(original) == 1, f'Re-audit native scope note {original!r}'
        text = text.replace(original, note)
    # Explain the scope at the trade-company hooks without changing their effects.
    trade_company_notes = {
        'on_added_to_trade_company':
            '# ROOT is the province joining the company. Its owner gains mercantilism if the owner has the flag.',
        'on_removed_from_company':
            '# ROOT is the province leaving the company. The owner flag gates both the mercantilism and production losses.',
        'on_company_formed':
            '# ROOT is the province and FROM is the country forming the trade company. This hook has an empty body.',
        'on_company_disolved':
            '# ROOT is the province and FROM is the country dissolving the trade company. This hook has an empty body.',
    }
    for hook, note in trade_company_notes.items():
        old_note = f'# root = location, from = country doing it\n{hook} ='
        assert text.count(old_note) == 1, f'Re-audit the native scope note for {hook}'
        text = text.replace(old_note, f'{note}\n{hook} =')
    # Clarify scope note in prose without triggering commented-code heuristics.
    rebel_scopes = '\t# ROOT = The winning country\n\t# FROM = The loosing country\n'
    assert text.count(rebel_scopes) == 1, 'Re-audit on_enforce_rebel_demands scope comment'
    text = text.replace(
        rebel_scopes,
        '\t# Scope: ROOT is the winning country; FROM is the losing country.\n',
    )
    emperor_notes = {
        '# FROM = Previous Emperor\n# ROOT = New Emperor \n':
            '# ROOT is the newly elected Holy Roman Emperor and FROM is the previous emperor.\n',
        '# FROM = Emperor, ROOT = Current Nation\n':
            '# FROM is the emperor at dismantling and ROOT is the current nation. The hook clears EmperorOfChina.\n',
        '# FROM = Old Emperor, ROOT = New Emperor\n':
            '# ROOT is the new Emperor of China and FROM is the former emperor. The hook records ROOT as EmperorOfChina.\n',
        '# FROM = New Emperor, ROOT = Old Emperor\n':
            '# ROOT is the outgoing Emperor of China and receives the penalties. FROM is the successor.\n',
    }
    for original, note in emperor_notes.items():
        assert text.count(original) == 1, f'Re-audit native emperor scopes for {original.strip()}'
        text = text.replace(original, note)
    scope_notes = (
        ("# FROM = country doing the exploring, ROOT = province discovered", "on_explore_coast",
         "# ROOT is the discovered coastal province and FROM is the exploring country."),
        ("# THIS = Province, FROM = Country who Propogated", "on_convert_by_trade_policy",
         "# THIS is the province converted by the trade policy and FROM is the country that spread its religion."),
        ("# FROM = old owner", "on_province_owner_change",
         "# FROM is the former owner of the province whose ownership changed."),
        ("# THIS = Province, FROM = Country", "on_regiment_recruited",
         "# THIS is the recruitment province and FROM is the country raising the regiment."),
        ("# THIS = Province, FROM = Country, ROOT = Merc Unit", "on_mercenary_recruited",
         "# ROOT is the recruited mercenary unit, THIS is its recruitment province, and FROM is the hiring country."),
        ("# THIS = One province in the state", "on_add_pasha",
         "# THIS is one province in the state receiving a pasha. The hook uses its owner."),
        ("# THIS = One province in the state", "on_remove_pasha",
         "# THIS is one province in the state losing its pasha. The hook uses its owner."),
        ("# THIS = Province", "on_janissaries_raised",
         "# THIS is the province where Janissaries are raised. This hook has an empty body."),
        ("# FROM = Previous Country, ROOT = Province", "on_company_chartered",
         "# ROOT is the chartered province and FROM is the country that previously held it."),
        ("# ROOT = Overlord, FROM = Minor", "on_dependency_gained",
         "# ROOT is the overlord and FROM is the country that just became its subject."),
        ("# ROOT = Overlord, FROM = Minor", "on_dependency_lost",
         "# ROOT is the former overlord and FROM is the country that ceased to be its subject."),
        ("# ROOT = New vassal, FROM = Overlord", "on_create_vassal",
         "# ROOT is the newly created vassal and FROM is the overlord creating it."),
        ("# ROOT = Country establishing it", "# First province in state is set",
         "# ROOT is the country establishing the holy order in the state."),
        ("# THIS = Colony, ROOT = Colony, FROM = Home province", "on_minority_expelled =",
         "# THIS and ROOT are the destination colony province; FROM is the home province."),
        ("# THIS = Raiding country, FROM = Sea province", "on_raid_coast =",
         "# THIS is the raiding country and FROM is the raided sea province."),
        ("# ROOT = Tag that captured the flagship, FROM = Tag that lost the flagship", "on_flagship_captured =",
         "# ROOT is the country that captured the flagship and FROM is the country that lost it."),
        ("# ROOT = Tag that destroyed the flagship, FROM = Tag that lost the flagship", "on_flagship_destroyed =",
         "# ROOT is the country that destroyed the flagship and FROM is the country that lost it."),
        ("# this = Released country, FROM = Releasing country", "on_country_released =",
         "# THIS is the released country and FROM is the releasing country."),
        ("# ROOT = province, FROM = country", "on_trade_good_changed =",
         "# ROOT is the province whose trade good changed and FROM is the triggering country."),
        ("# this = country", "on_loan_repaid =",
         "# THIS is the country repaying a loan."),
        ("# this = country", "on_rebels_break_country =",
         "# THIS is the country broken by rebels."),
        ("# this = country",
         "## Fires when you fire or replace your ADM advisor, in the moment before they are actually removed from their post.",
         "# THIS is the country dismissing or replacing its ADM advisor."),
        ("# this = country", "on_pre_dip_advisor_fired =",
         "# THIS is the country dismissing or replacing its DIP advisor."),
        ("# this = country", "on_pre_mil_advisor_fired =",
         "# THIS is the country dismissing or replacing its MIL advisor."),
        ("# this = country", "on_post_adm_advisor_fired =",
         "# THIS is the country after its ADM advisor leaves office."),
        ("# this = country", "on_post_dip_advisor_fired =",
         "# THIS is the country after its DIP advisor leaves office."),
        ("# this = country", "on_post_mil_advisor_fired =",
         "# THIS is the country after its MIL advisor leaves office."),
        ("# this = new target, from = previous target (both can be non-existent tag)", "on_change_revolution_target =",
         "# THIS is the new revolution target and FROM is the previous target (either may not exist)."),
        ("# this = curia controller (enactor of the bull)", "on_golden_bull_enacted =",
         "# THIS is the curia controller enacting the golden bull."),
        ("# root = winning country, from = loser country", "on_war_won =",
         "# Scope: ROOT is the war-winning country; FROM is the defeated country."),
        ("# root = winning country, from = loser country", "on_main_war_won =",
         "# Scope: ROOT is the main war-winning country; FROM is the defeated war leader."),
    )
    for original, anchor, note in scope_notes:
        source = f'{original}\n{anchor}'
        assert text.count(source) == 1, f'Re-audit native scope note for {anchor}'
        text = text.replace(source, f'{note}\n{anchor}')
    demotion_example = '\t#on_culture_demoted_effect_remove_all_free_slots = yes\n'
    assert text.count(demotion_example) == 1, 'Re-audit the commented culture-demotion effect'
    text = text.replace(demotion_example, '')
    battle_lost_note = '# root = location, from = winner country\non_battle_lost_province ='
    assert text.count(battle_lost_note) == 1, 'Re-audit on_battle_lost_province scope comment'
    text = text.replace(
        battle_lost_note,
        '# Scope: ROOT is the battle location province; FROM is the winning country.\non_battle_lost_province =',
    )
    client_state_note = '# this = new client state, from = parent country\non_create_client_state ='
    assert text.count(client_state_note) == 1, 'Re-audit on_create_client_state scope comment'
    text = text.replace(
        client_state_note,
        '# The new client state is this; from is its parent country, so FROM-scoped effects target the parent.\non_create_client_state =',
    )
    dismantle_rev_note = (
        '# THIS = Revolutionary country being beaten, FROM = Country enforcing the peace treaty\n'
        'on_dismantle_revolution ='
    )
    assert text.count(dismantle_rev_note) == 1, 'Re-audit on_dismantle_revolution scope comment'
    text = text.replace(
        dismantle_rev_note,
        '# Scope: THIS is the defeated revolutionary country; FROM is the country enforcing the peace treaty.\n'
        'on_dismantle_revolution =',
    )
    old_estate_effect = '\t#on_bi_yearly_pulse_estate_privileges_effect = yes\n'
    assert text.count(old_estate_effect) == 1, 'Re-audit commented estate privileges effect in on_bi_yearly_pulse_3'
    text = text.replace(old_estate_effect, '')
    old_merc_event = '\t\t#100 = mercs.7\n'
    assert text.count(old_merc_event) == 1, 'Re-audit commented mercs.7 entry in on_bi_yearly_pulse_4'
    text = text.replace(old_merc_event, '')
    on_action_inline_notes = (
        ('\t# ambrosian_republic_effect = yes\n',
         '\t# Native note: Milan handles the Ambrosian Republic through its own disaster chain rather than here.\n'),
        ('\t\t#100 = espionage_events.1\n',
         '\t\t# Native note: espionage_events.1 is omitted from this bi-yearly random pool in EU4 1.37.\n'),
        ('on_thri_yearly_pulse = {\n\t#events = {\n\t#\tflavor_dan.100',
         'on_thri_yearly_pulse = {\n\t# Native note: this pulse keeps no fixed events list active above the random pool.\n\t#\tflavor_dan.100'),
    )
    for original, note in on_action_inline_notes:
        assert text.count(original) == 1, f'Re-audit native on_action comment {original.splitlines()[0]!r}'
        text = text.replace(original, note)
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
