"""Source contracts only; these checks do not execute EU4 triggers."""
import json
import re
from clausewitz_testlib import read, named_block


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

uzh = read('common/on_actions/RIP_UZH_on_actions.txt')
assert named_block(uzh, 'on_war_won').count('uzh_sg_war_won_effect = yes') == 1
print(f'PASS: Novgorod scope, Uzhhorod war hook, {len(nodes)} Mission anchors and policy gates (static only)')
