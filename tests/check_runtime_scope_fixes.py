"""Source contracts only; these checks do not execute EU4 triggers."""
import json
import re
import sys
from clausewitz_testlib import ROOT, read, named_block, keyed_blocks, vanilla_root


diplomacy = read('common/new_diplomatic_actions/00_diplomatic_actions.txt')
loans = [block for _, block in keyed_blocks(diplomacy, 'add_entry') if 'name = SIZE_OF_LOANS' in block]
assert len(loans) == 2
for block, weight in zip(loans, (10, -20)):
    export = named_block(block, 'export_to_variable')
    assert 'value = trigger_value:num_of_loans' in export
    assert 'who = FROM' in export and 'variable_name = ai_value' in export
    assert 'num_of_loans = 1' in named_block(block, 'FROM')
    assert f'value = {weight}' in named_block(block, 'multiply_variable')
on_actions = read('common/on_actions/00_on_actions.txt')
hook = named_block(on_actions, 'on_trade_good_changed')
coal_if = named_block(named_block(hook, 'ROOT'), 'if')
coal = named_block(coal_if, 'limit')
assert re.search(r'is_empty = no\s+is_city = yes\s+trade_goods = coal\s+'
                 r'has_manufactory_trigger = yes\s+base_production = 2', coal)
assert 'owner' not in coal and 'economic_ideas' not in coal
owner_gate = named_block(coal_if[coal_if.index('{') + 1:], 'if')
assert 'owner = { exists = yes }' in named_block(owner_gate, 'limit')
assert re.search(r'owner = \{\s*if = \{\s*limit = \{ economic_ideas = 3 \}\s*'
                 r'PREV = \{ add_base_production = -1 \}', owner_gate)
loan = named_block(on_actions, 'on_loan_repaid')
assert re.search(r'limit = \{\s*exists = yes\s*\}\s*if = \{\s*'
                 r'limit = \{ economic_ideas = 4 \}\s*add_inflation = -0.05', loan)
assert 'tag = VLD' not in read('decisions/NovgorodZalesyeDecisions.txt')
assert 'tag = SMK' not in read('decisions/PolesianBelarusianNations.txt')
random_events = read('events/RandomEvents.txt')
claims_event = random_events.split('\n\tid = 728\n', 1)[1].split('\n# Improve the Capital', 1)[0]
claim_trigger = named_block(claims_event, 'trigger')
claim_immediate = named_block(claims_event, 'immediate')
for block in (claim_trigger, named_block(claim_immediate, 'random_owned_province')):
    assert 'is_capital = no' in block
    assert 'NOT = { num_of_cities = 2 }' in block
assert 'is_neighbor_of = ROOT' in named_block(claim_immediate, 'random_rival_country')
assert 'FROM = { economic_ideas = 3 }' not in hook
assert 'NOT = { owner = { exists = yes has_reform = jap_gokaido_reform } }' in on_actions
assert 'FROM = { exists = yes has_reform = religious_permanent_revolution_reform }' in on_actions
new_age = named_block(on_actions, 'on_new_age')
assert 'events = {\n\t\tflavor_rus.44' in new_age
assert re.search(
    r'set_age_passed_global_flag = yes\s+if = \{\s*limit = \{ exists = yes \}\s+'
    r'remove_all_age_timed_modifiers = yes.*?'
    r'ITA_gain_100_splendor_flag.*?add_splendor = 100\s*\}\s*\}',
    new_age,
    re.S,
), 'on_new_age modifier/flag cleanup must be guarded by exists = yes'
game = vanilla_root()
if game:
    sys.path.insert(0, str(ROOT / 'tools'))
    from build_runtime_scope_fixes import outputs
    for path, expected in outputs(game):
        assert read(path) == expected, path
else:
    print('SKIP: exact vanilla delta (installed EU4 not found)')


decision = named_block(read('decisions/NovgorodZalesyeDecisions.txt'), 'nov_north_slavic_consolidation')
allow = named_block(decision, 'allow')
anchor = named_block(allow, '33')
assert 'trade_share' in anchor and 'node = novgorod' not in allow
assert 'country = ROOT' in anchor and 'share = 50' in anchor

# Each generated Mission node checks the share at its actual 1.37 anchor and
# buildings inside a member-province iterator, never directly at country scope.
nodes = json.loads(read('tools/data/trade_nodes_1_37.json'))['nodes']
generated = read('common/scripted_triggers/rip_church_nodes_generated.txt')
for node, province in nodes:
    gate = named_block(generated, f'rip_church_node_{node}_potential')
    anchor = named_block(gate, str(province))
    assert 'trade_share = { country = ROOT share = 50 }' in anchor
    parish = named_block(anchor, 'any_trade_node_member_province')
    assert 'has_building = temple' in parish and 'has_building = cathedral' in parish
    assert 'owned_by = ROOT' in parish
policy = read('common/trading_policies/RIP_MOS_RUS_trading_policies.txt')
for gate_name in ('can_select', 'can_maintain'):
    gate = named_block(policy, gate_name)
    assert re.search(r'FROM\s*=\s*\{\s*trade_share\s*=', gate)
    parish = named_block(gate.replace('{', '{\n'), 'any_trade_node_member_province')
    assert 'has_building = temple' in parish and 'has_building = cathedral' in parish

hooks = read('common/scripted_effects/01_scripted_effects_for_on_actions.txt')
for hook, expected in [('on_province_owner_change_government_effect', 8),
                       ('on_trade_good_changed_government_effect', 2)]:
    body = named_block(hooks, hook)
    checks = re.findall(r'\b(owner|FROM)\s*=\s*\{\s*exists\s*=\s*yes\s+has_reform\s*=', body)
    assert len(checks) == expected, hook
    assert checks.count('FROM') == (2 if 'owner_change' in hook else 0), hook
    for m in re.finditer(r'\b(owner|FROM)\s*=\s*\{', body):
        depth = 1
        i = m.end()
        while i < len(body) and depth > 0:
            if body[i] == '{': depth += 1
            elif body[i] == '}': depth -= 1
            i += 1
        inner = body[m.end():i-1]
        if 'has_reform' in inner or 'chr_great_chernihiv' in inner:
            assert re.search(r'\bexists\s*=\s*yes\b', inner), (hook, inner[:120])

uzh = read('common/on_actions/RIP_UZH_on_actions.txt')
assert named_block(uzh, 'on_war_won').count('uzh_sg_war_won_effect = yes') == 1
print(f'PASS: Novgorod scope, Uzhhorod war hook, {len(nodes)} Mission anchors and policy gates (static only)')
