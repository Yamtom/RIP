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
