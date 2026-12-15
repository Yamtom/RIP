"""Government readout contracts against gameplay sources, not runtime proof."""
import importlib.util
import re
import subprocess
import sys
from clausewitz_testlib import ROOT, read, keyed_blocks, named_block, normalized, vanilla_root
from clausewitz_testlib import read_custom_localization
from check_vanilla_mission_sync import dump, parse
if vanilla_root() is None:  # the builder reads the native government window as it is imported
    print('SKIP: the government status UI is built from the installed game window')
    sys.exit(0)
spec = importlib.util.spec_from_file_location('government_status', ROOT/'tools/build_government_status_ui.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
subprocess.run([sys.executable, '-B', str(ROOT/'tools/build_government_status_ui.py'), '--check'], check=True)

# Every displayed rate/condition must match a gameplay branch, including stacked penalties.
source = read('common/government_mechanics/rip_kyivan_cesarstvo.txt')
for power, factors in [(g.concord,g.concord_factors),(g.gathering,g.gather_factors)]:
    actual = set()
    for _, branch in keyed_blocks(named_block(source,power),'range_modifier'):
        m = re.search(r'monthly_'+power+r'\s*=\s*(-?[\d.]+)',branch)
        if m:
            trigger=named_block(branch,'trigger')
            actual.add((normalized(trigger[trigger.index('{')+1:trigger.rfind('}')]),float(m[1])))
    displayed={(normalized(trigger),float(value)) for _,trigger,value,_ in factors}
    assert actual == displayed, (power, actual ^ displayed)
annual_source=normalized(read('events/RIP_KRU_RuthenianDecadence.txt'))
for _,trigger,value,_ in g.annual:
    expected=normalized('if = { limit = { '+trigger+' } change_variable = { which = ruthenian_decadence value = '+str(value)+' } }')
    assert expected in annual_source, expected

custom=read('common/custom_gui/rip_government_status.txt')
gui=read('interface/countrygovernmentview.gui')
dynamic=read_custom_localization('government_status')
loc=g.LOC
for language in ('english','french','german','spanish'):
    government_loc=read(f'localisation/replace/RIP_shared_government_status_l_{language}.yml')
    resolution_tooltips=re.findall(r'^\s*(rip_gov_rv_state_\w+_[tl]_tt):0 "(.*)"\s*$',government_loc,re.MULTILINE)
    assert len(resolution_tooltips)==12, (language,len(resolution_tooltips))
    for key, text in resolution_tooltips:
        assert '"' not in text, f'unescaped quote in {language}:{key}'
        order = key.split('_')[4]
        payment = {'english': 'Paid on confirmation', 'french': 'Paiement à la confirmation',
                   'german': 'Zahlung bei Bestätigung', 'spanish': 'Se paga al confirmar'}[language]
        assert payment in text and text.count(f'$rip_gov_rv_cost_{order}$') == 1, (language, key)
        assert f'$rip_gov_rv_fx_{order}$' in text and f'$rip_gov_rv_name_{order}$' in text
for name in re.findall(r'custom_text_box = \{ name = (\w+)', custom):
    assert f'name = "{name}" scripted = yes' in gui
    assert name in loc and name+'_tt' in loc
for name in re.findall(r'custom_window = \{ name = (\w+)', custom):
    assert f'name = "{name}" scripted = yes' in gui
for key in re.findall(r'localisation_key = (\w+)',dynamic):
    assert key in loc, key
for func in re.findall(r'\[Root\.(\w+)\]', '\n'.join(loc.values())):
    assert f'name = {func}\n' in dynamic, func
for _, button in keyed_blocks(custom, 'custom_button'):
    effect = dict(parse(button)[0][1])['effect']
    effect = str(effect)
    assert set(re.findall(r"'(?:set|clr)_country_flag', '(\w+)'", effect)) <= {f'rip_gov_page_{i}' for i in range(3)}
assert not re.search(r'\b(set_variable|change_variable|add_country_modifier)\s*=', custom)
# Explicit first-match semantics keep fallback and percentage buckets deterministic.
for _, block in keyed_blocks(dynamic,'defined_text'):
    assert 'random = no' in block
for name in ['RipGovMinorityShare','RipGovExcludedShare']:
    start=dynamic.index('name = '+name)
    chunk=dynamic[start:dynamic.index('\n}\n',start)]
    thresholds=[float(v) for v in re.findall(r'value = ([\d.]+)',chunk)]
    assert thresholds==[i/100 for i in range(100,0,-1)]
    for value,want in [(0,0),(.0999,9),(.1,10),(.1499,14),(.15,15),(.2999,29),(.3,30),(1,100)]:
        shown=next((round(t*100) for t in thresholds if value>=t),0)
        assert shown==want
# The decadence row is read through a ladder, never through [Root.<variable>.GetValue]: that form fails while the variable does not exist yet (the first yearly review
# creates it) and the engine then writes one error line per frame (measured in EU4 1.37.5: 9.3 million lines in five hours).
assert not [key for key, text in loc.items() if '.GetValue]' in text], 'a government panel row prints a country variable with GetValue'
chunk = dynamic[dynamic.index('name = RipGovDecadence'):]
chunk = chunk[:chunk.index('\n}\n')]
assert [float(v) for v in re.findall(r'value = ([\d.]+)', chunk)] == [float(i) for i in range(100, 0, -1)]
for value, want in [(0, '0'), (0.5, '0'), (1, '1'), (74.9, '74'), (75, '75'), (89, '89'), (90, '90'), (100, '100')]:
    shown = next((str(t) for t in range(100, 0, -1) if value >= t), '0')
    assert shown == want
assert 'has_country_flag = rip_decadence_initialized' in chunk
assert 'Not started' in loc[re.findall(r'localisation_key = (\w+)', chunk)[-1]], 'the row must say that the number has not started before the first yearly review'
# No native widget was modified or deleted; panels are appended inside the supported root.
start=gui.index('\n# Generated read-only RIP government explanations.\n')
end=gui.index('\n}',gui.index(f'name = "{g.PANEL_NAMES[-1]}"'))+2
assert gui[:start]+gui[end+1:]==g.native
assert 'x=550 y=12' in gui and 'x=470 y=320' in gui
# The resolutions ledger: a head and a card for each institution, docked at the top of the column or under a status panel.
ledger = importlib.util.spec_from_file_location('government_resolution_ledger', ROOT/'tools/government_resolution_ledger.py')
ledger_module = importlib.util.module_from_spec(ledger); ledger.loader.exec_module(ledger_module)
assert ledger_module.TOP_Y == 12 and ledger_module.STATUS_Y == 12 + 320 + 4
assert 'x=470 y=%d' % ledger_module.HEAD_H in gui and all('x=470 y=%d' % h in gui for h in ledger_module.HEIGHTS)
# Every panel fits within the native 1024-wide root. In a 768-high viewport at 1x UI scale (root y=140) the head and the tallest card fit under the
# 320-high status panel, and in a 720-high one two cards fit at the top of an empty column. The cards of the town charters and of the chancery are
# equally high, so the position of a card does not depend on which of the two stands above it.
assert 550 + 470 <= 1024
tall = max(ledger_module.HEIGHTS)
assert 140 + ledger_module.STATUS_Y + ledger_module.HEAD_H + ledger_module.GAP + tall <= 768
assert 140 + ledger_module.TOP_Y + ledger_module.HEAD_H + 2 * (ledger_module.GAP + tall) <= 720
assert all(140 + y + h <= 768 for y, h, _ in g.GEOMETRY.values())
heights = {group[0]: ledger_module.card_height(group[4]) for group in ledger_module.GROUPS}
assert heights['Municipal'] == heights['Chancery'], heights
# Text stays clear of the frame (12 px of ornament on every side) in every window of the ledger.
for panel_name, _, rows in g.PANELS:
    if not panel_name.startswith('rip_gov_rv_'):
        continue
    window_height = g.GEOMETRY[panel_name][1]
    for widget in rows:
        m = re.search(r'x=(\d+) y=(\d+) \}\s*(?:font|scale).*?(?:maxWidth = (\d+) maxHeight = (\d+)|scale = ([\d.]+))', widget)
        if not m:
            continue
        x, y = int(m[1]), int(m[2])
        width, height = (int(m[3]), int(m[4])) if m[3] else (round(82 * float(m[5])), round(82 * float(m[5])))
        assert x >= 12 and x + width <= 470 - 12 and y >= 12 and y + height <= window_height - 12, (panel_name, widget[:80], x, y, width, height)
# The Rada panel says what the bar says: the runner-up on the left, the dominant bloc on the right, the grip at the thresholds the generator uses.
kru_spec = importlib.util.spec_from_file_location('build_kru_rada', ROOT/'tools/build_kru_rada.py')
kru = importlib.util.module_from_spec(kru_spec)
kru_spec.loader.exec_module(kru)
tip = loc['rip_gov_kru_second_tt']
assert 'SECOND by influence stands on the LEFT' in tip and 'dominant bloc' in tip and 'on the RIGHT' in tip
bar_tip = loc['rip_gov_kru_bar_tt']
for threshold, move in kru.GRIP:
    assert f'leader_influence_{threshold}' in dynamic or f'kru_leader_influence_{threshold} = yes' in dynamic, threshold
assert 'a quarter, a half and three quarters at 50, 55 and 60' in bar_tip
# each Rada row explains itself; one shared wall of text returned would fail here
rada_tips = [loc[f'rip_gov_kru_{row}_tt'] for row in ('title', 'leader', 'second', 'opposition', 'voice', 'bar')]
assert len(set(rada_tips)) == len(rada_tips) and all(len(t.split()) <= 40 for t in rada_tips), rada_tips
assert [n for n, _ in kru.GRIP] == [60, 55, 50] and [m for _, m in kru.GRIP] == [0.75, 0.5, 0.25]
for key in ('rip_gov_kru_leader', 'rip_gov_kru_second', 'rip_gov_kru_opposition', 'rip_gov_kru_bar'):
    assert key in custom and key + '_tt' in loc, key
assert 'Right (leads)' in loc['rip_gov_kru_leader'] and 'Left (second)' in loc['rip_gov_kru_second']
assert 'tag = KRU kru_holds_rada_reform = yes' in read('common/custom_gui/rip_government_status.txt')
assert 'falls below 15%' in loc['rip_gov_cesar_recovery_tt']
assert loc['rip_gov_cesar_eligible'] == '[Root.RipGovIntegration]'
for key in ('rip_gov_RipGovIntegration_1', 'rip_gov_RipGovIntegration_2', 'rip_gov_RipGovIntegration_3'):
    assert loc[key]
for row, family, factors in (
    ('concord', 'CesarThroneNow', g.concord_factors),
    ('gather', 'CesarPeoplesNow', g.gather_factors),
):
    for name, trigger, rate, _ in factors:
        assert f'[Root.{family}{name}]' in loc[f'rip_gov_cesar_{row}']
        assert trigger in next(block for block in g.DYNAMIC if f' name = {family}{name}\n' in block)
        assert f'{rate:+g}' in loc[f'rip_gov_{family}{name}_0']
assert 'at most three of its six ordinances' in loc['rip_gov_hlc_crown_slots_tt']
assert 'hlc_ordinance_slot_free' not in loc['rip_gov_hlc_crown_slots_tt']
assert 'single ten-year council session' in loc['rip_gov_hlc_purpose_tt']
assert 'hlc_boyar_council_session' not in loc['rip_gov_hlc_purpose_tt']
assert 'Rada Consent' in loc['rip_gov_lit_retinues_price']

# Reject text overflow using the installed game's actual bitmap-font advances.
# This checks all dynamic alternatives, including the all-institutions case.
font_source = (g.GAME / 'gfx/fonts/vic_18.fnt').read_text(encoding='utf-8-sig')
advances = {int(code): int(width) for code, width in re.findall(r'char id=(\d+).*?xadvance=(-?\d+)', font_source)}
def text_width(value):
    return sum(advances.get(ord(c), 12) for c in re.sub(r'§.', '', value))
definitions = {re.search(r'name = (\w+)', b)[1]: re.findall(r'localisation_key = (\w+)', b) for b in g.DYNAMIC}
def longest(value):
    def expand(match):
        alternatives = [longest(loc[key]) for key in definitions[match[1]]]
        return max(alternatives, key=lambda v: max(map(text_width, v.split('\n'))))
    return re.sub(r'\[Root\.(\w+)\]', expand, value)
overflows = []
for panel_name, _, rows in g.PANELS:
    panel_height = g.GEOMETRY.get(panel_name, (12, 320))[1]
    for widget in rows:
        match = re.search(r'y=(\d+).*?text = "(\w+)" maxWidth = (\d+) maxHeight = (\d+)', widget)
        if not match:
            continue
        y, key, width, height = int(match[1]), match[2], int(match[3]), int(match[4])
        expanded = longest(loc[key]).rstrip('\n')
        widest = max(map(text_width, expanded.split('\n')))
        if widest > width or len(expanded.split('\n')) * 18 > height or y + height > panel_height:
            overflows.append((key, widest, width, height, expanded))
assert not overflows, overflows
for locale in ('french', 'german', 'spanish'):
    catalogue = read(f'localisation/replace/RIP_shared_government_status_l_{locale}.yml')
    translated = dict(re.findall(r'(?m)^ (\w+):0 "([^"\r\n]*)"$', catalogue))
    def expand_cesar(value):
        return re.sub(r'\[Root\.(\w+)\]',
                      lambda match: max((expand_cesar(translated[k]) for k in definitions[match[1]]),
                                        key=text_width),
                      value)
    for row, limit in (('eligible', 426), ('concord', 393), ('gather', 393), ('purpose', 390), ('recovery', 426)):
        assert max(map(text_width, expand_cesar(translated[f'rip_gov_cesar_{row}']).replace('\\n', '\n').split('\n'))) <= limit, (locale, row)
assert 'Kyivan Metryka' in loc['rip_gov_cesar_title']
assert 'Imperial Chancery' not in '\n'.join(loc.values())
assert 'Orders on the left' not in '\n'.join(loc.values())
assert 'Ready for a new resolution' not in '\n'.join(loc.values())
assert '+10% maximum manpower' not in loc['rip_gov_vln_banners_action_tt']
assert 'three years after this effect expires' in loc['rip_gov_hlc_example_action_tt']
# All nine action states include the complete source trigger, not a second
# hand-maintained approximation. Native cooldowns are explicitly not inferred.
for source_file, abilities in {
    'rip_vln_magnate_senate.txt': ['vln_summon_the_senate', 'vln_call_up_the_magnate_banners', 'vln_buy_off_a_magnate_house'],
    'rip_lit_pany_rada.txt': ['lit_seek_the_radas_confirmation', 'lit_the_radas_own_retinues', 'lit_win_over_a_wavering_lord'],
    'rip_hlc_boyar_council.txt': ['hlc_confirm_the_boyars_in_office', 'hlc_counter_the_foreign_claimant', 'hlc_make_an_example_of_a_defiant_boyar'],
}.items():
    source_text = read('common/government_mechanics/' + source_file)
    for ability in abilities:
        contract = named_block(named_block(source_text, ability), 'trigger')
        dyn_unwrapped = re.sub(r'\btrigger\s*=\s*\{\s*exists\s*=\s*yes\b', 'trigger = {', normalized(dynamic))
        assert normalized(contract) in dyn_unwrapped, ability

# --- Rows that quote numbers must quote the numbers the modifiers really have ---------------------------------------
MODIFIER_WORDS = {
    # modifier key: (words used in the panel, scale, unit). None = said together with another key.
    'advisor_cost': ('advisor costs', 100, '%'), 'diplomatic_reputation': ('diplomatic reputation', 1, ''),
    'improve_relation_modifier': ('improve relations', 100, '%'), 'global_unrest': ('national unrest', 1, ''),
    'culture_conversion_cost': ('culture conversion cost', 100, '%'), 'global_tax_modifier': ('national tax', 100, '%'),
    'nobles_loyalty_modifier': ("nobles' loyalty", 100, '%'), 'global_manpower_modifier': ('national manpower', 100, '%'),
    'tolerance_heretic': ('tolerance of heretics and heathens', 1, ''), 'tolerance_heathen': None,
    'church_loyalty_modifier': ('church loyalty', 100, '%'), 'defensiveness': ('defensiveness', 100, '%'),
    'hostile_attrition': ('hostile attrition', 1, ''), 'land_maintenance_modifier': ('land maintenance', 100, '%'),
    'production_efficiency': ('production efficiency', 100, '%'), 'burghers_loyalty_modifier': ("burghers' loyalty", 100, '%'),
    'max_absolutism': ('maximum absolutism', 1, ''), 'yearly_corruption': ('yearly corruption', 1, ''),
    'state_maintenance_modifier': ('state maintenance', 100, '%'), 'promote_culture_cost': ('culture promotion cost', 100, '%'),
    'manpower_recovery_speed': ('manpower recovery', 100, '%'),
}


def said(key, value):
    words, scale, unit = MODIFIER_WORDS[key]
    return f"{'+' if value > 0 else '-'}{abs(round(value * scale, 6)):g}{unit} {words}"


def modifier_values(source, name):
    body = named_block(source, name)
    return {k: float(v) for k, v in re.findall(r'(?m)^\s*(\w+)\s*=\s*(-?[\d.]+)\s*$', body[body.index('{') + 1:body.rindex('}')])}


def check_ordinances(mech, modifiers, tips, abilities=None):
    """The six crown ordinances: a button each, priced as its row says, a ten-year modifier whose numbers the row quotes."""
    problems = []
    names = re.findall(r'(?m)^\t\t(hlc_enact_\w+_ordinance) = \{', mech)
    if len(names) != 6 or len(set(re.findall(r'icon = (GFX_\w+)', mech))) != 6:
        problems.append(f'the crown mechanic must have six buttons with six different icons, found {names}')
    for key, label, power, _, modifier, effect in g.ORDINANCES:
        button = f'hlc_enact_{key.lower()}_ordinance'
        try:
            block = named_block(mech, button)
        except KeyError:
            problems.append(f'{button} is missing')
            continue
        flat = normalized(block)
        if flat.count(f'{power.lower()}_power_cost = 50') != 2:
            problems.append(f'{button} is not priced 50 {power} in both its trigger and its effect, as its row says')
        # No engine cooldown: seen in EU4 1.37.5 that one enacted ordinance put its cooldown on the other five buttons (tests/check_hlc_ordinances.py).
        if f'name = {modifier} duration = 3650' not in flat or 'cooldown_years = 0' not in flat or 'cooldown_token' in flat:
            problems.append(f'{button} does not add {modifier} for 3650 days with no engine cooldown')
        tip = tips.get(f'rip_gov_hlc_crown_{key.lower()}_tt', '')
        for mod_key, value in modifier_values(modifiers, modifier).items():
            if MODIFIER_WORDS[mod_key] and said(mod_key, value) not in tip:
                problems.append(f'the {label} row does not quote {said(mod_key, value)}')
    return problems


def snake(camel):
    return re.sub(r'(?<!^)(?=[A-Z])', '_', camel).lower()


def button_asks(block):
    """The separate conditions of a button's trigger, custom tooltips opened up."""
    asked = set()
    for key, value in parse(named_block(block, 'trigger'))[0][1]:
        if key == 'custom_trigger_tooltip':
            asked |= {dump([item]) for item in value if item[0] != 'tooltip'}
        else:
            asked.add(dump([(key, value)]))
    return asked


def check_resolutions(mech, modifiers, reforms, tips, triggers):
    """The six institutional resolutions: priced, shared token, ten-year modifier, quoted numbers, held through the right reforms."""
    problems = []
    mechanics = {'Municipal': 'rip_municipal_resolutions_mechanic', 'Chancery': 'rip_chancery_resolutions_mechanic', 'Register': 'rip_register_resolutions_mechanic'}
    in_force = normalized(named_block(triggers, 'rip_gov_resolution_in_force'))
    for key, held, label, power, _, modifier, _ in g.RESOLUTIONS:
        button = 'rip_resolution_' + snake(key)
        institution = next(name for name in mechanics if key.startswith(name))
        try:
            block = named_block(named_block(mech, mechanics[institution]), button)
        except KeyError:
            problems.append(f'{button} is not a button of {mechanics[institution]}')
            continue
        flat = normalized(block)
        if flat.count(f'{power.lower()}_power_cost = 50') != 2 or 'add_treasury' in flat or 'rip_gov_review_cost_effect = yes' not in flat:
            problems.append(f'{button} does not pay {power} power in trigger and effect and then the shared ducat payment')
        for needle in ('is_at_war = no', 'stability = 0', 'treasury = 50', 'cooldown_token = rip_gov_institutional_resolution',
                       'cooldown_years = 10', f'name = {modifier} duration = 3650', 'rip_gov_resolution_lock_over = yes',
                       'NOT = { rip_gov_resolution_in_force = yes }'):
            if needle not in flat:
                problems.append(f'{button} lacks {needle}')
        if f'has_country_modifier = {modifier}' not in in_force:
            problems.append(f'rip_gov_resolution_in_force does not look for {modifier}')
        # The panel tooltip answers every requirement the button asks, no fewer and no more.
        listed = {'is_at_war = no': 'Peace', 'stability = 0': 'Stability', 'treasury = 50': 'Ducats',
                  'NOT = { rip_gov_resolution_in_force = yes }': 'NoneInForce', 'rip_gov_resolution_lock_over = yes': 'LockOver',
                  f'{power.lower()}_power_cost = 50': power}
        asked = button_asks(block) - {held}
        for item in sorted(asked - set(listed)):
            problems.append(f'{button} asks {item}, which the panel tooltip does not list')
        for item in sorted(set(listed) - asked):
            problems.append(f'the panel tooltip lists {item}, which {button} does not ask')
        shown = [text for name, text in tips.items() if re.fullmatch(rf'rip_gov_rv_state_{key}_\w+_tt', name)]
        if not shown or any(f'[Root.RipGovResNeed{need}]' not in text for text in shown for need in listed.values()):
            problems.append(f'{button}: a panel tooltip does not answer every requirement live')
        for mod_key, value in modifier_values(modifiers, modifier).items():
            if MODIFIER_WORDS[mod_key] and said(mod_key, value) not in tips['rip_gov_rv_fx_' + key]:
                problems.append(f'the resolution list does not quote {said(mod_key, value)} for {label}')
    for reform, mechanic in (('vln_magdeburg_rights', 'rip_municipal_resolutions_mechanic'), ('lit_ruthenian_chancery_reform', 'rip_chancery_resolutions_mechanic'),
                             ('het_regimental_system_reform', 'rip_register_resolutions_mechanic'), ('rip_cossacks_reform', 'rip_register_resolutions_mechanic'),
                             ('vln_cossack_host_reform', 'rip_register_resolutions_mechanic'), ('rip_hetman_cossacks_reform', 'rip_register_resolutions_mechanic')):
        if mechanic not in named_block(named_block(reforms[reform][1], reform), 'government_abilities'):
            problems.append(f'{reform} does not enable {mechanic}')
    return problems


MODS_HLC = read('common/event_modifiers/west_ukraine_modifiers.txt')
MODS_RES = read('common/event_modifiers/rip_government_review_modifiers.txt')
REFORM_FILES = {}
for reform_path in sorted((ROOT / 'common/government_reforms').glob('*.txt')):
    source = reform_path.read_text(encoding='latin-1')
    for reform_name in re.findall(r'(?m)^(\w+) = \{', source):
        REFORM_FILES[reform_name] = (reform_path.name, source)
tips = {k: v for k, v in loc.items()}
MECH_HLC = read('common/government_mechanics/rip_hlc_austrian_reorganization.txt')
MECH_RES = read('common/government_mechanics/rip_institutional_resolutions.txt')
TRIG_RES = read('common/scripted_triggers/rip_government_review_triggers.txt')
for problem_list in (check_ordinances(MECH_HLC, MODS_HLC, tips), check_resolutions(MECH_RES, MODS_RES, REFORM_FILES, tips, TRIG_RES)):
    assert not problem_list, problem_list

# The decision and the events that used to carry the resolutions are gone: nothing may fire or read them.
assert not (ROOT / 'decisions/RIP_InstitutionalReviews.txt').exists() and not (ROOT / 'events/RIP_InstitutionalReviews.txt').exists()
for retired in ('rip_gov_review.1', 'rip_gov_review.2', 'rip_gov_review.3', 'rip_gov_can_review_', 'rip_gov_review_available', 'rip_gov_review_municipal', 'rip_gov_review_chancery', 'rip_gov_review_register'):
    for folder in ('common', 'decisions', 'events', 'missions', 'localisation', 'customizable_localization', 'interface'):
        for file in (ROOT / folder).rglob('*'):
            if file.is_file() and file.suffix in {'.txt', '.yml', '.gui', '.gfx'}:
                assert retired not in file.read_text(encoding='utf-8-sig', errors='replace'), (retired, file)

# --- Planted violations: the contracts above must notice what they are meant to notice -------------------------------
planted = {
    'a crown ordinance paid in the wrong power': lambda: check_ordinances(MECH_HLC.replace('mil_power_cost = 50', 'dip_power_cost = 50'), MODS_HLC, tips),
    'a crown ordinance that stays for ever': lambda: check_ordinances(MECH_HLC.replace('name = hlc_urbarial_ordinance_modifier\n\t\t\t\t\tduration = 3650', 'name = hlc_urbarial_ordinance_modifier\n\t\t\t\t\tduration = -1', 1), MODS_HLC, tips),
    'two crown ordinances on one picture': lambda: check_ordinances(MECH_HLC.replace('GFX_rip_toleration_ordinance', 'GFX_rip_urbarial_ordinance'), MODS_HLC, tips),
    'a row that quotes another number': lambda: check_ordinances(MECH_HLC, MODS_HLC.replace('global_tax_modifier = 0.05\n\tnobles_loyalty_modifier = -0.05\n}\n\n# The bottom row', 'global_tax_modifier = 0.08\n\tnobles_loyalty_modifier = -0.05\n}\n\n# The bottom row'), tips),
    'a resolution that forgets the shared token': lambda: check_resolutions(MECH_RES.replace('cooldown_token = rip_gov_institutional_resolution', 'cooldown_years = 10', 1), MODS_RES, REFORM_FILES, tips, TRIG_RES),
    'a resolution paid in the wrong power': lambda: check_resolutions(MECH_RES.replace('mil_power_cost = 50', 'adm_power_cost = 50'), MODS_RES, REFORM_FILES, tips, TRIG_RES),
    'a resolution with no stability condition': lambda: check_resolutions(MECH_RES.replace('stability = 0', 'always = yes', 1), MODS_RES, REFORM_FILES, tips, TRIG_RES),
    'a button condition the panel does not list': lambda: check_resolutions(MECH_RES.replace('treasury = 50', 'treasury = 50 prestige = 0', 1), MODS_RES, REFORM_FILES, tips, TRIG_RES),
    'a panel tooltip that drops the live answers': lambda: check_resolutions(MECH_RES, MODS_RES, REFORM_FILES, {k: v.replace('[Root.RipGovResNeedPeace]', '') for k, v in tips.items()}, TRIG_RES),
    'a resolution missing from the in-force trigger': lambda: check_resolutions(MECH_RES, MODS_RES, REFORM_FILES, tips, TRIG_RES.replace('has_country_modifier = rip_gov_register_muster', 'always = no')),
    'a reform that lost its resolution buttons': lambda: check_resolutions(MECH_RES, MODS_RES, {**REFORM_FILES, 'lit_ruthenian_chancery_reform': (REFORM_FILES['lit_ruthenian_chancery_reform'][0], REFORM_FILES['lit_ruthenian_chancery_reform'][1].replace('rip_chancery_resolutions_mechanic', 'x', 1))}, tips, TRIG_RES),
}
unseen = [name for name, run in planted.items() if not run()]
assert not unseen, f'planted violations not caught: {unseen}'
print(f'GOVERNMENT STATUS PASS: native wiring, source-matched rate branches, percentage boundaries and deterministic outputs; {len(g.ORDINANCES)} crown ordinances and {len(g.RESOLUTIONS)} resolutions pinned to their mechanics ({len(planted)} planted violations caught); runtime unverified.')
