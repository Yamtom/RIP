"""The institutional resolutions as a ledger: one card per institution, one medallion per resolution.

The six paid resolutions are buttons in the mechanics box on the left of the government window
(common/government_mechanics/rip_institutional_resolutions.txt). This module builds the panel on the right
that explains them. It used to be one block of text; the readout is now a head (what stands, how long the
term runs) and a card for each institution the country holds. A row repeats the button's own medallion
and says, in the order a player asks: what the order is called, what it costs, what it does for ten
years and whether it can be passed now.

The ledger shows one institution at a time. Its next button cycles through institutions
the country holds. Both the header and card dock below an active status panel.
"""

STATUS_Y = 336       # under the 320-high status panel (12 + 320 + 4)
TOP_Y = 12
GAP = 4
WIDTH = 470
INSET = 24           # inner surface starts at x=13; text starts 24 px from the outer edge ...
INSET_R = 24         # ... and right-aligned text ends 24 px from the right edge (inside x=457 surface)
PAD_HEAD_TOP = 19    # clears the 13 px gold frame of tiles_dialog.dds by 6 px
HEAD_LINE_STEP = 19  # two vic_18 rows (y=19, y=38; each maxHeight=18 -> ends at 56)
HEAD_H = 70          # 56 + 14 px bottom clearance (>= 12 px frame check, inside 57 px inner surface)
PAD_TOP = 22         # card title clears the top gold border & corner filigree (9 px below y=13)
PAD_BOTTOM = 16      # space below the last line of the card (>= 12 px frame check)
LINE = 18            # vic_18
CARD_TOP = PAD_TOP + 24     # card title (y=22, h=18) + 6 px gap -> first row starts at y=46
ROW_GAP = 12                # space between the two resolution rows (fits the divider without overlap)

# group key, title, who holds it, the two resolutions (keys of RESOLUTIONS in build_government_status_ui.py)
GROUPS = [
    ('Municipal', 'mun', "Town Charters", 'rip_gov_has_municipal_review = yes', ('MunicipalCharters', 'MunicipalAccounts')),
    ('Chancery', 'cha', "Chancery Rolls", 'rip_gov_has_chancery_review = yes', ('ChanceryService', 'ChanceryRights')),
    ('Register', 'reg', "Host Register", 'rip_gov_has_register_review = yes', ('RegisterMuster', 'RegisterSettlement')),
]

# what each order does for its ten years, in the words of the tooltip and of the modifier tests
EFFECTS = {
    'MunicipalCharters': "+5% production efficiency, +5% burghers' loyalty,\n-5 maximum absolutism",
    'MunicipalAccounts': "+5% national tax, -0.025 yearly corruption,\n-5% burghers' loyalty",
    'ChanceryService': "-5% state maintenance, -0.025 yearly corruption,\n-5% nobles' loyalty",
    'ChanceryRights': "-10% culture promotion cost, -0.5 national unrest,\n-5% national tax",
    'RegisterMuster': "+5% manpower recovery, +5% land maintenance",
    'RegisterSettlement': "-0.5 national unrest, -5% national manpower",
}
ICONS = {
    'MunicipalCharters': 'GFX_rip_resolution_municipal_charters', 'MunicipalAccounts': 'GFX_rip_resolution_municipal_accounts',
    'ChanceryService': 'GFX_rip_resolution_chancery_service', 'ChanceryRights': 'GFX_rip_resolution_chancery_rights',
    'RegisterMuster': 'GFX_rip_resolution_register_muster', 'RegisterSettlement': 'GFX_rip_resolution_register_settlement',
}


def lines(key):
    return EFFECTS[key].count(chr(10)) + 1


def row_height(key):
    """title, the effect lines, then the cost and the state on one line; a gap before the next row."""
    return LINE * (lines(key) + 2) + ROW_GAP


def card_height(keys):
    return CARD_TOP + sum(row_height(k) for k in keys) - ROW_GAP + PAD_BOTTOM


# every distinct card height needs its own background sprite
HEIGHTS = sorted({card_height(keys) for _, _, _, _, keys in GROUPS})


def card_sprite(height):
    return f'GFX_rip_government_reviews_card_{height}_bg'


def build_ledger(g, status_any):
    """Return (windows, geometry): windows are (name, gate, rows), geometry maps a window name to (y, height, sprite)."""
    loc, choice = g['loc'], g['choice']
    resolutions = {key: (held, label, power, power_test, modifier) for key, held, label, power, power_test, modifier, _ in g['RESOLUTIONS']}
    held = [group[3] for group in GROUPS]
    windows, geometry = [], {}

    def widget(name, content, x, y, width, height, scripted, fmt='left', tooltip=None):
        """A scripted box carries `content` itself (its tooltip is wired through custom_gui); a static one points at a shared key."""
        if scripted:
            loc(name, content)
            loc(name + '_tt', tooltip)
            g['CONTROLS'].append(f'custom_text_box = {{ name = {name} potential = {{ exists = yes }} tooltip = {name}_tt }}')
            return (f'instantTextBoxType = {{ name = "{name}" scripted = yes position = {{ x={x} y={y} }} font = "vic_18" '
                    f'text = "{name}" maxWidth = {width} maxHeight = {height} format = {fmt} }}')
        return (f'instantTextBoxType = {{ name = "{name}" position = {{ x={x} y={y} }} font = "vic_18" '
                f'text = "{content}" maxWidth = {width} maxHeight = {height} format = {fmt} }}')

    # shared text: what the order is called, what it costs, what it does
    for key, (_, label, power, _, _) in resolutions.items():
        loc('rip_gov_rv_name_' + key, '§Y' + label + '§!')
        loc('rip_gov_rv_cost_' + key, f'50 ¤   50 £{power.lower()}')
        effect = EFFECTS[key]
        if key in ('RegisterMuster', 'RegisterSettlement'):
            benefit, drawback = effect.split(', ')
            effect = f'§G{benefit}§!, §R{drawback}§!'
        loc('rip_gov_rv_fx_' + key, effect)
    for title_key, _, title, _, _ in GROUPS:
        loc('rip_gov_rv_group_' + title_key, '§Y' + title + '§!')

    ladders = {}
    for key, (holder, label, power, power_test, modifier) in resolutions.items():
        states = [(f'has_country_modifier = {modifier}', '§YIn force§!'),
                  ('rip_gov_resolution_in_force = yes', '§RAnother order in force§!'),
                  ('NOT = { rip_gov_resolution_lock_over = yes }', '§RLocked for ten years§!'),
                  ('is_at_war = yes', '§RAt war§!'),
                  ('NOT = { stability = 0 }', '§RStability below 0§!'),
                  ('NOT = { treasury = 50 }', '§RNeeds 50 ducats§!'),
                  (f'NOT = {{ {power_test} }}', f'§RNeeds 50 {power}§!')]
        ladders[key] = choice('RipGovResState' + key, states, '§GReady§!')

    # The same six requirements the button checks, each answered live, so the panel never names fewer
    # blocking reasons than the button does. The last two are the button's own sentences.
    def need(name, unmet):
        return choice('RipGovResNeed' + name, [(unmet, '§Rnot met§!')], '§Gmet§!')

    peace = need('Peace', 'is_at_war = yes')
    stable = need('Stability', 'NOT = { stability = 0 }')
    ducats = need('Ducats', 'NOT = { treasury = 50 }')
    free = need('NoneInForce', 'rip_gov_resolution_in_force = yes')
    term = need('LockOver', 'NOT = { rip_gov_resolution_lock_over = yes }')
    powers = {power: need(power, f'NOT = {{ {power_test} }}')
              for _, _, power, power_test, _ in resolutions.values()}

    def tooltip(key):
        power = resolutions[key][2]
        return (f'$rip_gov_rv_name_{key}$ · 10 years\n$rip_gov_rv_fx_{key}$\n'
                f'Paid on confirmation in the left panel: $rip_gov_rv_cost_{key}$\n'
                f'Peace: {peace}\nStability at least 0: {stable}\n'
                f'50 ¤: {ducats}\n50 £{power.lower()}: {powers[power]}\n'
                f'No order in force: {free}\nTen years since the last order: {term}')

    for low in (False, True):
        tag = 'l' if low else 't'
        y0 = STATUS_Y if low else TOP_Y
        gate_status = status_any if low else f'NOT = {{ {status_any} }}'
        right = WIDTH - INSET - INSET_R
        # head: what stands, and the term (the title on the left, the term on the right)
        head = 'rip_gov_rv_head_' + tag
        rows = [
            widget(f'rip_gov_rev_title_{tag}', '§YInstitutional Resolutions§!', INSET, PAD_HEAD_TOP, 200, LINE, True, tooltip=g['res_title_tip']),
            widget(f'rip_gov_rev_left_{tag}', g['res_left'], INSET + 200, PAD_HEAD_TOP, right - 200, LINE, True, fmt='right', tooltip=g['res_now_tip']),
            widget(f'rip_gov_rev_now_{tag}', 'In force: ' + g['res_name'], INSET, PAD_HEAD_TOP + HEAD_LINE_STEP, right, LINE, True, tooltip=g['res_now_tip']),
        ]
        review_gate = ('OR = { rip_gov_has_municipal_review = yes rip_gov_has_chancery_review = yes rip_gov_has_register_review = yes '
                       'rip_gov_resolution_in_force = yes NOT = { rip_gov_resolution_lock_over = yes } }')
        windows.append((head, f'{review_gate} {gate_status}', rows))
        geometry[head] = (y0, HEAD_H, 'GFX_rip_government_reviews_head_bg')

        for index, (group, short, title, holder, keys) in enumerate(GROUPS):
            height = card_height(keys)
            name = f'rip_gov_rv_{short}0_{tag}'
            choices = [f'AND = {{ {h} has_country_flag = rip_gov_page_{i} }}' for i, h in enumerate(held)]
            # With no valid selection, show the first institution still held.
            fallback = ' '.join(f'NOT = {{ {h} }}' for h in held[:index])
            gate = f'{holder} {gate_status} OR = {{ {choices[index]} AND = {{ NOT = {{ OR = {{ {" ".join(choices)} }} }} {fallback} }} }}'

            suffix = f'{short}0_{tag}'
            card = [widget(f'rip_gov_rv_group_{group}_{suffix}', 'rip_gov_rv_group_' + group, INSET, PAD_TOP, 360, LINE, False)]
            other = [(index + n) % len(held) for n in range(1, len(held))]
            available = 'OR = { ' + ' '.join(held[i] for i in other) + ' }'
            button = 'rip_gov_rv_next_' + suffix
            clear = ' '.join(f'clr_country_flag = rip_gov_page_{i}' for i in range(len(held)))
            select = ' '.join(('if' if n == 0 else 'else_if') + f' = {{ limit = {{ {held[i]} }} set_country_flag = rip_gov_page_{i} }}' for n, i in enumerate(other))
            g['CONTROLS'].append(f'custom_button = {{ name = {button} potential = {{ exists = yes {available} }} trigger = {{ exists = yes {holder} {available} }} effect = {{ {clear} {select} }} }}')
            card.append(f'guiButtonType = {{ name = "{button}" scripted = yes position = {{ x=416 y={PAD_TOP - 2} }} quadTextureSprite = "GFX_arrow_right_big" }}')
            r = CARD_TOP
            for key in keys:
                n = lines(key)
                content = LINE * (n + 2)
                state_name = f'rip_gov_rv_state_{key}_{suffix}'
                card += [
                    f'iconType = {{ name = "rip_gov_rv_icon_{key}_{suffix}" spriteType = "{ICONS[key]}" position = {{ x=20 y={r + (content - 45) // 2} }} scale = 0.55 }}',
                    widget(f'rip_gov_rv_title_{key}_{suffix}', 'rip_gov_rv_name_' + key, 74, r, 372, LINE, False),
                    widget(f'rip_gov_rv_effect_{key}_{suffix}', 'rip_gov_rv_fx_' + key, 74, r + LINE, 372, LINE * n, False),
                    widget(f'rip_gov_rv_price_{key}_{suffix}', 'rip_gov_rv_cost_' + key, 74, r + LINE * (n + 1), 180, LINE, False),
                    widget(state_name, ladders[key], 256, r + LINE * (n + 1), WIDTH - INSET_R - 256, LINE, True, fmt='right', tooltip=tooltip(key)),
                ]
                r += row_height(key)
                if key == keys[0]:
                    card.append(f'iconType = {{ name = "rip_gov_rv_rule_{suffix}" spriteType = "GFX_native_building_divider" position = {{ x=74 y={r - ROW_GAP // 2 - 1} }} }}')
            windows.append((name, gate, card))
            geometry[name] = (y0 + HEAD_H + GAP, height, card_sprite(height))
    return windows, geometry
