"""Build scripted church panes and province rite controls for EU4 1.37.
Exact vanilla host overrides are necessary: EU4 attaches scripted children to named hosts.
"""
from pathlib import Path
import argparse,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from clausewitz_testlib import matching_brace,vanilla_root,named_block,brace_error
ROOT=Path(__file__).resolve().parents[1]; GAME=vanilla_root()
ap=argparse.ArgumentParser(); ap.add_argument('--check',action='store_true'); args=ap.parse_args()
defs=[]; feature_defs=[]; outputs={}; text_bindings=set()
NO_TIP=set()
RIP_NATIVE_MARK='\n# RIP resource hover and functional replacements for retired native selectors.\n'
RIP_PANEL_MARK='\n# RIP church custom controls, descendants of the supported host.\n'
def vanilla_interface(file):
    """Vanilla interface text, or the committed one with its RIP inserts removed.
    Without an install only countryreligionview.gui can be rebuilt: both of its hosts
    just receive appended blocks, so cutting them back out restores the vanilla text.
    provinceview.gui is trimmed on insertion and cannot be restored: it returns None
    and the province panel is left exactly as committed."""
    if GAME is not None:
        return (GAME/'interface'/file).read_text(encoding='utf-8-sig')
    if file!='countryreligionview.gui': return None
    s=(ROOT/'interface'/file).read_text(encoding='utf-8-sig')
    s=s.replace('name = "current_patriarch_authority_text" scripted = yes',
                'name = "current_patriarch_authority_text"')
    for host,mark in (('countryreligionview',RIP_PANEL_MARK),('orthodox_specific_window',RIP_NATIVE_MARK)):
        name=re.search(r'name\s*=\s*"'+host+'"',s)
        start=s.rfind('windowType',0,name.start())
        opening=s.index('{',start); closing=matching_brace(s,opening)
        cut=s.find(mark,opening,closing)
        if cut>=0: s=s[:cut]+s[closing:]
    return s
# Derive the GUI transaction from the live decision, including regional and
# historical gates. Do not maintain a weaker parallel path to state conversion.
adoption=named_block((ROOT/'decisions/GreekCatholicDecisions.txt').read_text(encoding='utf-8-sig'),'convert_to_greek_catholic_decision')
def decision_field(key):
    match=re.search(r'\b'+key+r'\s*=\s*\{',adoption)
    opening=adoption.index('{',match.start())
    return adoption[opening+1:matching_brace(adoption,opening)]
outputs['common/scripted_triggers/rip_church_gui_generated.txt']='# Generated from convert_to_greek_catholic_decision.\nrip_church_gui_can_adopt_union = {\n'+decision_field('potential')+decision_field('allow')+'\n}\n'
outputs['common/scripted_effects/rip_church_gui_generated.txt']='# Generated guarded GUI transaction; the decision remains authoritative.\nrip_church_gui_adopt_union_effect = {\n if = { limit = { rip_church_gui_can_adopt_union = yes }\n'+decision_field('effect')+'\n }\n}\n'
def text(name,x,y,w=440,h=42,font='vic_18',align='left',tip=True):
    if name not in text_bindings:
        tip_clause=f' tooltip = {name}_tt' if tip else ''
        defs.append(f'custom_text_box = {{ name = {name} potential = {{ always = yes }}{tip_clause} }}')
        text_bindings.add(name)
        if not tip: NO_TIP.add(name)
    return f'''instantTextBoxType = {{
 name = "{name}" scripted = yes position = {{ x={x} y={y} }} font = "{font}"
 text = "{name}" maxWidth = {w} maxHeight = {h} format = {align}
}}'''
# No scale parameter on purpose: EU4 1.37.5 ignores `scale` on a button whose sprite is a textSpriteType (button_type_8 and every
# GFX_standard_button_N), so a narrowed one stays at full width. Measured in the game on 2026-10-18; choose a sprite of the width needed.
def button(name,x,y,trigger,effect,potential='always = yes',sprite='GFX_standard_button_224',frame=None,label=True,tooltip=None):
    frame_clause='' if frame is None else f' frame = {{ number = {frame} trigger = {{ always = yes }} }}'
    tooltip_key=tooltip or name+'_tt'
    button_label=label if isinstance(label,str) else name if label else ''
    defs.append(f'''custom_button = {{
 name = {name} potential = {{ {potential} }} trigger = {{ {trigger} }}
 effect = {{ {effect} }} tooltip = {tooltip_key}{frame_clause}
}}''')
    return f'''guiButtonType = {{
 name = "{name}" scripted = yes position = {{ x={x} y={y} }}
 quadTextureSprite = "{sprite}" buttonText = "{button_label}" buttonFont = "vic_18"
}}'''

def feature_button(name,x,y,trigger,effect,sprite='GFX_standard_button_71',frame=None,label=False,scale=1):
    frame_clause='' if frame is None else f' frame = {{ number = {frame} trigger = {{ always = yes }} }}'
    feature_defs.append(f'''custom_button = {{
 name = {name} potential = {{ always = yes }} trigger = {{ {trigger} }}
 effect = {{ {effect} }} tooltip = {name}_tt{frame_clause}
}}''')
    return f'''guiButtonType = {{
 name = "{name}" scripted = yes position = {{ x={x} y={y} }}
 quadTextureSprite = "{sprite}" buttonText = "{name if label else ''}" buttonFont = "vic_18" scale = {scale}
}}'''

def feature_text(name,x,y,w=440,h=42,font='vic_18',align='left',tip=True):
    tip_clause=f' tooltip = {name}_tt' if tip else ''
    if not tip: NO_TIP.add(name)
    feature_defs.append(f'custom_text_box = {{ name = {name} potential = {{ always = yes }}{tip_clause} }}')
    return f'''instantTextBoxType = {{
 name = "{name}" scripted = yes position = {{ x={x} y={y} }} font = "{font}"
 text = "{name}" maxWidth = {w} maxHeight = {h} format = {align}
}}'''

def shield(name,x,y,target,potential,sprite):
    defs.append(f'''custom_shield = {{
 name = {name} potential = {{ {potential} }} trigger = {{ always = yes }}
 global_event_target = {target} open_country = yes tooltip = {name}_tt
}}''')
    return f'''guiButtonType = {{
 name = "{name}" scripted = yes position = {{ x={x} y={y} }}
 quadTextureSprite = "{sprite}" buttonFont = "vic_18"
}}'''

def gc_tabs(page):
    # Fixed navigation rail shared by all three Union pages.
    y=110
    return (button('rip_church_gc_union_tab_'+page,121,y,'OR = { religion = greek_catholic religion = catholic }',
                   'rip_church_gc_open_union_effect = yes',sprite='GFX_tab_small_116',frame=2 if page=='union' else 1)+
            button('rip_church_gc_curia_tab_'+page,237,y,'religion = greek_catholic',
                   'rip_church_gc_open_curia_effect = yes',sprite='GFX_tab_small_116',frame=2 if page=='curia' else 1))

def art(name,sprite,x,y,scale=1):
    return f'iconType = {{ name = "{name}" spriteType = "{sprite}" position = {{ x={x} y={y} }} scale = {scale} alwaystransparent = yes }}'

def church_header(body,page):
    return (art('rip_church_window_banner_'+page,'GFX_rip_church_window_banner',18,19,0.94)+
            # Banner band is rows 28..61; vic_22 capitals span +5..+16 of the box, so y=35 centres them (was 43: 2px above the band's lower edge).
            text('rip_church_gc_heading',28,35,w=419,h=24,font='vic_22',align='center',tip=False)+
            card('rip_church_header_'+page,34,73,407,30,
                 text('rip_church_gui_shared_status',8,8,w=391,h=22,font='vic_18',align='center'))+
            # The native inactive tab ends at row 30; the rail's gold row is
            # 14px below its origin. Selected tabs cover that joined rail.
            art('rip_church_tab_rail_'+page,'GFX_macro_diplomacy_line',13,126,449/418)+gc_tabs(page))

def section(body,name,y,feature=False,tip=False):
    # Section titles repeat their banner, so they carry no tooltip unless asked.
    title=(feature_text if feature else text)(name,45,y+4,w=385,h=20,font='vic_18',align='center',tip=tip)
    return body+art(name+'_banner','GFX_rip_church_section_banner',71,y,0.8)+title


insets=[
 'corneredTileSpriteType = { name = "GFX_rip_church_union_frame" textureFile = "gfx/interface/tiles_dialog.dds" size = { x=475 y=660 } borderSize = { x=32 y=32 } }',
 'corneredTileSpriteType = { name = "GFX_rip_church_union_surface" textureFile = "gfx/interface/copts_blessing_slot.dds" size = { x=449 y=634 } borderSize = { x=8 y=8 } }',
 'corneredTileSpriteType = { name = "GFX_rip_church_rite_frame" textureFile = "gfx/interface/tiles_dialog.dds" size = { x=475 y=327 } borderSize = { x=32 y=32 } }',
 'corneredTileSpriteType = { name = "GFX_rip_church_rite_surface" textureFile = "gfx/interface/copts_blessing_slot.dds" size = { x=449 y=301 } borderSize = { x=8 y=8 } }',
 'spriteType = { name = "GFX_rip_church_window_banner" textureFile = "gfx/interface/province_history_entry_banner.dds" }',
 'spriteType = { name = "GFX_rip_church_section_banner" textureFile = "gfx/interface/copts_blessing_title_banner.dds" }'
]
def panel(name,condition,body,x=540,y=8,clean=False):
    defs.append(f'custom_window = {{ name = {name} potential = {{ {condition} }} }}')
    background = ('GFX_rip_church_union_frame' if clean else 'GFX_country_religion_view_bg')
    scale = '' if clean else 'scale = 0.86'
    hit_test = 'alwaystransparent = no' if clean else ''
    native_church = name in ('rip_church_ro_panel','rip_ro_holy_cities_panel','rip_church_gc_panel','rip_church_gc_curia_panel','rip_church_gc_parishes_panel')
    if native_church:
        background='GFX_rip_church_ro_frame'
        scale='scale = 0.782537'
    height=560 if native_church else 680 if clean else 550
    if name in ('rip_church_ro_panel','rip_ro_holy_cities_panel'):
        background='GFX_rip_ro_native_frame'
        scale=''
        body=art(name+'_surface','GFX_rip_ro_native_surface',13,13)+body
    if name == 'rip_church_rite_panel':
        # Same window language as the Union/Curia pages, but sized to its content.
        background='GFX_rip_church_rite_frame'
        scale=''
        height=327
        body=art(name+'_surface','GFX_rip_church_rite_surface',13,13)+body
    if name in ('rip_church_gc_panel','rip_church_gc_curia_panel','rip_church_gc_parishes_panel'):
        background='GFX_rip_church_union_frame'
        scale=''
        height=660
        body=art(name+'_surface','GFX_rip_church_union_surface',13,13)+body
    position = f'position = {{ x={x} y={y} }}'
    if height == 660:
        position = (f'if_resolution = {{ max_height = 807 position = {{ x={x} y=-36 }} }} '
                    f'if_resolution = {{ min_height = 808 {position} }}')
    return f'''windowType = {{
 name = "{name}" scripted = yes {position} size = {{ x=475 y={height} }}
 moveable = 0
 iconType = {{ name = "{name}_bg" spriteType = "{background}" position = {{ x=0 y=0 }} {scale} {hit_test} }}
 {body}
}}'''
# Each card is a real parent: children use local UPPER_LEFT coordinates.
def card(name,x,y,w,h,body):
    # Layout groups have no texture: the native dialog is the single surface.
    return f'windowType = {{ name = "{name}" position = {{ x={x} y={y} }} size = {{ x={w} y={h} }} Orientation = "UPPER_LEFT" moveable = 0 '+body+' }'

def framed(name,sprite,x,y):
    # 64px artwork, 1.52 times the old 42px icons, inside a 70px slot.
    return art(name+'_frame','GFX_rip_church_policy_slot',x,y,1.2)+art(name,sprite,x+3,y+3,1)

def state_badge(name,x,y,ready,tooltip,scale=1,click_through=False):
    """Native trigger check/cross beside a read-only state, never a button."""
    result=''
    for state,gate,sprite in (
        ('ready',ready,'GFX_text_yes'),
        ('blocked','NOT = { '+ready+' }','GFX_text_no'),
    ):
        key=name+'_'+state
        defs.append(f'custom_icon = {{ name = {key} potential = {{ {gate} }} tooltip = {tooltip} }}')
        transparent=' alwaystransparent = yes' if click_through else ''
        result+=f'iconType = {{ name = "{key}" scripted = yes spriteType = "{sprite}" position = {{ x={x} y={y} }} scale = {scale}{transparent} }}'
    return result

# Same native font, parent geometry and slot hit area as the Union window.
# Policies are our real transactions; retired native Orthodox icons stay inert.
# One surface and a shared header with the Union pane. Four equal-height rows;
# detailed regional effects and network instructions belong in hover tooltips.
RO_CARD_X,RO_CARD_Y,RO_CARD_W,RO_CARD_H,RO_CARD_PITCH=28,188,419,74,78
RO_TILE_Y,RO_TILE_W,RO_TILE_H,RO_ARROW_W=108,117,66,24
RO_BUTTON_Y=508
insets.extend([
 'corneredTileSpriteType = { name = "GFX_rip_ro_native_frame" textureFile = "gfx/interface/tiles_dialog.dds" size = { x=475 y=560 } borderSize = { x=32 y=32 } }',
 'corneredTileSpriteType = { name = "GFX_rip_ro_native_surface" textureFile = "gfx/interface/copts_blessing_slot.dds" size = { x=449 y=534 } borderSize = { x=8 y=8 } }',
 'spriteType = { name = "GFX_rip_ro_native_header" textureFile = "gfx/interface/rip_ro_native_header.dds" }',
])
ro=art('rip_church_ro_native_header','GFX_rip_church_window_banner',18,19,0.94)
ro+=text('rip_church_ro_heading',28,35,w=375,h=24,font='vic_22',align='center',tip=False)
ro+=card('rip_church_ro_status_card',34,67,407,30,
         text('rip_church_ro_status',8,8,w=391,h=22,align='center'))
# Reuse the translated tile readouts rather than emitting the obsolete fuel/slots/network keys.
for i,(key,sprite) in enumerate((
    ('fervor','GFX_rip_church_ro_fervor'),
    ('nodes','GFX_rip_church_ro_network'),
    ('policies','GFX_rip_church_ro_authority'),
)):
    tile_x=34+i*(RO_TILE_W+RO_ARROW_W)
    tile=art(f'rip_church_ro_{key}_symbol',sprite,4,4,0.28)
    # vic_18 throughout: EU4 1.37.5 declares no vic_14 and logs "No font with name vic_14" for every box that names it. A vic_18
    # line is 18px, so the label box is 18 high and the value and sub boxes sit 2px lower than they did at vic_14.
    tile+=text(f'rip_church_ro_{key}_label',18,4,w=96,h=18,font='vic_18',align='left')
    tile+=text(f'rip_church_ro_{key}_value',4,22,w=109,h=20,font='vic_18',align='center')
    tile+=text(f'rip_church_ro_{key}_sub',4,44,w=109,h=18,font='vic_18',align='center')
    ro+=card(f'rip_church_ro_{key}_tile',tile_x,RO_TILE_Y,RO_TILE_W,RO_TILE_H,tile)
    if i<2:
        ro+=art(f'rip_church_ro_cycle_arrow_{i}','GFX_rip_church_ro_cycle_arrow',
                tile_x+RO_TILE_W,RO_TILE_Y+(RO_TILE_H-24)//2)
for i,k in enumerate(('war','mercy','building','mission')):
    x,y=RO_CARD_X,RO_CARD_Y+i*RO_CARD_PITCH
    # The emblem artwork stands on its own. The separate active frame remains
    # the selected-state indicator; no blessing-slot tile sits beneath it.
    policy=''
    policy+=button(f'rip_church_icon_{k}_button',230,0,
                   f'rip_church_ro_jurisdiction = yes OR = {{ has_country_flag = rip_church_icon_{k} rip_church_can_activate_{k} = yes }}',
                   f'rip_church_toggle_{k}_effect = yes',sprite='button_type_8',
                   label='rip_church_icon_toggle_label',tooltip=f'rip_church_icon_{k}_button_tt')
    policy+=art('rip_church_'+k+'_art','GFX_rip_church_policy_'+k,3,3,1)
    defs.append(f'custom_icon = {{ name = rip_church_{k}_active_frame potential = {{ has_country_flag = rip_church_icon_{k} }} }}')
    policy+=f'iconType = {{ name = "rip_church_{k}_active_frame" scripted = yes spriteType = "GFX_rip_church_policy_active" position = {{ x=0 y=0 }} scale = 1.2 alwaystransparent = yes }}'
    policy+=text(f'rip_church_icon_{k}_label',82,2,w=140,h=18,font='vic_18',align='left',tip=False)
    # This line reports eligibility and cost; the separate frame marks an active policy.
    policy+=text(f'rip_church_icon_{k}_state',230,37,w=189,h=36,font='vic_18',align='center',tip=False)
    effect_art = {
        'war': ('defensiveness','discipline'),
        'mercy': ('local_autonomy','global_unrest'),
        'building': ('build_cost',),
        'mission': ('global_missionary_strength',),
    }[k]
    # Stack the full effect summaries on the left, leaving the button and its status line clear.
    for row, sprite in enumerate(effect_art):
        sprite_name='GFX_rip_church_effect_'+sprite
        declaration=f'spriteType = {{ name = "{sprite_name}" textureFile = "gfx/interface/ideas_EU4/{sprite}.dds" }}'
        if declaration not in insets: insets.append(declaration)
        policy+=art(f'rip_church_{k}_benefit_symbol_{row}',sprite_name,80+row*76,28,0.5)
    policy+=text(f'rip_church_icon_{k}_benefit',112,33,w=46,h=22,font='vic_18',align='left')
    if k == 'building':
        # Spell out that the discount covers all building categories; the
        # second line uses the unused space below the single construction icon.
        policy+=text(f'rip_church_icon_{k}_benefit_second',112,55,w=118,h=18,font='vic_18',align='left')
    else:
        policy+=text(f'rip_church_icon_{k}_benefit_second',188,33,w=40,h=22,font='vic_18',align='left')
    ro+=card('rip_church_ro_'+k+'_card',x,y,RO_CARD_W,RO_CARD_H,policy)
ro+=button('rip_church_nodes_button',34,RO_BUTTON_Y,'rip_church_ro_can_open_network_menu = yes',
           'country_event = { id = rip_church_nodes.1 }',sprite='button_type_8')
# The bottom-right corner belongs to the Holy Cities Register tile (x412..458). The schism action sits between the node button
# (x34..223) and the tile: the 105px standard button, six pixels clear of the tile (x301..406). It cannot be a narrowed
# button_type_8: EU4 ignores `scale` on a textSpriteType button, so the 0.85-scale version of this button was drawn at its full
# 189px (x229..418) and ran under the tile when the window was first opened in the game.
HOLY_OPEN_X,HOLY_OPEN_Y=412,496
RECONCILE_W=105
ro+=button('rip_church_reconcile_button',HOLY_OPEN_X-6-RECONCILE_W,RO_BUTTON_Y,'rip_church_can_reconcile = yes',
           'rip_church_ro_begin_reconciliation_effect = yes',
           'has_country_flag = rip_church_ro_schismatic',sprite='GFX_standard_button_105')
# Holy Cities Register: a tile in the bottom-right corner with the Russian Orthodox cross (religion
# frame 30) laid over it. It used to be the vanilla Coptic blessing tile at the top right, which read
# as a close button, and a second copy of it covered the Defender of the Faith header in the native
# window. The tile is the clickable face; the cross is decoration and takes no clicks.
ro+=f'guiButtonType = {{ name = "rip_ro_holy_cities_open" scripted = yes position = {{ x={HOLY_OPEN_X} y={HOLY_OPEN_Y} }} quadTextureSprite = "GFX_rip_church_ro_holy_tile" scale = 0.8 }}'
ro+=f'iconType = {{ name = "rip_ro_holy_cities_open_symbol" scripted = yes spriteType = "GFX_country_icon_religion" position = {{ x={HOLY_OPEN_X+7} y={HOLY_OPEN_Y+7} }} scale = 0.5 alwaystransparent = yes }}'
defs.append('custom_icon = { name = rip_ro_holy_cities_open_symbol potential = { always = yes } frame = { number = 30 trigger = { always = yes } } }')

# ---------------------------------------------------------------------------
# Holy Cities Register: read-only. Owner and faith are direct province-scope
# localisations, never cached variables or gameplay effects. A myth is the
# country variable rip_ro_myth_years_<city>: rip_ro_holy_cities_yearly_pulse_effect
# raises it by one a year up to 30. It is read only through check_variable (an
# unset variable counts as 0): a direct [Root.<variable>.GetValue] prints nothing
# until the variable is first set, and the window opens before that happens.
defs.append('custom_button = {\n name = rip_ro_holy_cities_open potential = { rip_church_ro_jurisdiction = yes } trigger = { rip_church_ro_jurisdiction = yes }\n effect = {\n  if = {\n   limit = { has_country_flag = rip_ro_holy_city_register_open }\n   clr_country_flag = rip_ro_holy_city_register_open\n  }\n  else = {\n   set_country_flag = rip_ro_holy_city_register_open\n  }\n }\n tooltip = rip_ro_holy_cities_open_tt\n}')

# The frame of a faith in the 32-frame religion strips is its `icon = N` in common/religions.
# The register used to carry a hand-typed table that was off by one or two places: Orthodox
# cities showed the Protestant cross and Jerusalem the Coptic one. Most likely faiths first.
RELIGION_FRAMES=(
 ('russian_orthodox',30),('orthodox',4),('greek_catholic',31),('catholic',1),('sunni',5),('shiite',6),
 ('coptic',14),('protestant',2),('reformed',3),('anglican',28),('hussite',22),('old_believer',32),
 ('ibadi',16),('jewish',20),('hinduism',8),('sikhism',15),('buddhism',24),('mahayana',23),
 ('vajrayana',25),('confucianism',9),('shinto',10),('zoroastrian',26),('animism',11),('shamanism',12),
 ('totemism',13),('nahuatl',17),('inti',18),('mesoamerican_religion',19),('norse_pagan_reformed',21),
 ('tengri_pagan_reformed',27),('dreamtime',29),
)
def religion_icons(path):
    """religion -> icon frame for one common/religions file: `icon = N` directly inside a faith block."""
    source=re.sub(r'#[^\n]*','',path.read_text(encoding='utf-8-sig',errors='replace'))
    frames,stack={},[]
    for m in re.finditer(r'([\w.\-]+)\s*=\s*\{|\}|\bicon\s*=\s*(\d+)',source):
        if m[0]=='}':
            if stack: stack.pop()
        elif m[1]:
            stack.append(m[1])
        elif len(stack)==2:
            frames[stack[1]]=int(m[2])
    return frames
declared={}
for folder in ([GAME/'common/religions'] if GAME is not None else [])+[ROOT/'common/religions']:
    for religion_file in sorted(folder.glob('*.txt')):
        declared.update(religion_icons(religion_file))
if GAME is not None:
    assert declared==dict(RELIGION_FRAMES), ('religion icon frames changed; update RELIGION_FRAMES', declared)
else:
    mod_only={r:f for r,f in declared.items() if r in ('russian_orthodox','greek_catholic','old_believer')}
    assert mod_only=={r:f for r,f in RELIGION_FRAMES if r in mod_only}, 'mod religion frames changed'

# One row per see. The two blessing icons are the two modifiers the matured myth adds, read from the
# modifier itself so that the window cannot show an effect the myth does not give.
faith_modifiers=(ROOT/'common/event_modifiers/RIP_faith_modifiers.txt').read_text(encoding='utf-8-sig')
HOLY_CITIES=[]
for key,province in (('novgorod',310),('moscow',295),('kyiv',280),('constantinople',151),('jerusalem',379)):
    block=named_block(faith_modifiers,'rip_ro_myth_'+key)
    effects=re.findall(r'(?m)^\s*(\w+)\s*=\s*-?\d',block[block.index('{')+1:])
    assert len(effects)==2, ('the register shows exactly two blessing icons per myth',key,effects)
    HOLY_CITIES.append((key,province,tuple(effects)))
def effect_sprite(effect):
    """Vanilla modifier icon; declared once however many places use it."""
    name='GFX_rip_church_effect_'+effect
    declaration=f'spriteType = {{ name = "{name}" textureFile = "gfx/interface/ideas_EU4/{effect}.dds" }}'
    if declaration not in insets: insets.append(declaration)
    if GAME is not None: assert (GAME/f'gfx/interface/ideas_EU4/{effect}.dds').exists(), effect
    return name
# The bar strip, the veil and the button tile are drawn by tools/build_ro_register_art.py (a 96x22 frame per year
# of a myth, 0..MYTH_YEARS, so the strip is 31 frames wide); tests/check_ro_blessing_window.py pins both ends.
MYTH_YEARS=30
insets.extend([
 'spriteType = { name = "GFX_rip_church_ro_myth_bar" textureFile = "gfx/interface/rip_church/ro_myth_bar.dds" noOfFrames = '+str(MYTH_YEARS+1)+' }',
 'spriteType = { name = "GFX_rip_church_ro_myth_veil" textureFile = "gfx/interface/rip_church/ro_myth_veil.dds" }',
 'spriteType = { name = "GFX_rip_church_ro_holy_tile" textureFile = "gfx/interface/rip_church/ro_holy_tile.dds" effectFile = "gfx/FX/buttonstate.lua" }',
])

# Window-local geometry (475x560 window, surface x13..462 / y13..547). A row is a 58px card:
#   faith slot 0..58 | name, owner, faith 64..230 | years and bar 232..328 | two blessing slots 335..407
HC_TOP,HC_PITCH,HC_ROW_H=148,60,58
HC_TEXT_X,HC_TEXT_W=64,166
HC_BAR_X,HC_BAR_Y,HC_BAR_W=232,35,96             # two lines sit above it: years left (y 1), what holds the count (y 18)
HC_BONUS_X,HC_BONUS_SLOT,HC_BONUS_Y=335,36,11    # the 58px slot sprite at 0.62 scale, two side by side
HC_SLOT_SCALE,HC_ICON_SCALE,HC_ICON_INSET=0.62,0.46875,3          # modifier icons are 64px: 30px in a 36px slot
def holy_city_row(i,key,province,effects):
    n=lambda suffix: f'rip_ro_holy_city_{key}_{suffix}'
    done=f'has_country_flag = rip_ro_myth_complete_{key}'
    row=art(n('slot'),'GFX_rip_church_policy_slot',0,0,1)
    # Faith of the province, by religion frame; the slot behind it is decoration.
    row+=f'iconType = {{ name = "{n("faith_icon")}" scripted = yes spriteType = "GFX_icon_religion" position = {{ x=7 y=7 }} scale = 0.7 alwaystransparent = yes }}'
    frames=''.join(f' frame = {{ number = {frame} trigger = {{ {province} = {{ religion = {religion} }} }} }}\n' for religion,frame in RELIGION_FRAMES)
    defs.append(f'custom_icon = {{\n name = {n("faith_icon")} potential = {{ always = yes }}\n{frames}}}')
    row+=text(n('name'),HC_TEXT_X,2,w=HC_TEXT_W,h=18,font='vic_18',tip=False)
    row+=text(n('owner'),HC_TEXT_X,20,w=HC_TEXT_W,h=18,font='vic_18',tip=False)
    row+=text(n('faith'),HC_TEXT_X,38,w=HC_TEXT_W,h=18,font='vic_18',tip=False)
    # The myth: years left, then what is holding the count, then a capacity bar with one frame per year. All three
    # carry the myth's tooltip, so they take the mouse (alwaystransparent = no); only the slots, veil and glow
    # let it through.
    row+=text(n('myth_progress'),HC_BAR_X,1,w=HC_BAR_W,h=18,font='vic_18',align='center')
    row+=text(n('myth_state'),HC_BAR_X,18,w=HC_BAR_W,h=18,font='vic_18',align='center')
    bar_frames=''.join(f' frame = {{ number = {years+1} trigger = {{ check_variable = {{ which = rip_ro_myth_years_{key} value = {years} }} }} }}\n'
                       for years in range(MYTH_YEARS,0,-1))+' frame = { number = 1 trigger = { always = yes } }\n'
    row+=f'iconType = {{ name = "{n("myth_bar")}" scripted = yes spriteType = "GFX_rip_church_ro_myth_bar" position = {{ x={HC_BAR_X} y={HC_BAR_Y} }} alwaystransparent = no }}'
    defs.append(f'custom_icon = {{\n name = {n("myth_bar")} potential = {{ always = yes }} tooltip = {n("myth_progress_tt")}\n{bar_frames}}}')
    # Blessing: the two modifier icons of the myth, each in a 36px slot. A veil dims them until the
    # myth matures; then a glow takes the veil's place. The slots and the veil never take the mouse.
    for slot,effect in enumerate(effects):
        x=HC_BONUS_X+slot*HC_BONUS_SLOT
        row+=art(n(f'bonus_slot_{slot}'),'GFX_rip_church_policy_slot',x,HC_BONUS_Y,HC_SLOT_SCALE)
        row+=f'iconType = {{ name = "{n(f"bonus_{slot}")}" scripted = yes spriteType = "{effect_sprite(effect)}" position = {{ x={x+HC_ICON_INSET} y={HC_BONUS_Y+HC_ICON_INSET} }} scale = {HC_ICON_SCALE} alwaystransparent = no }}'
        defs.append(f'custom_icon = {{ name = {n(f"bonus_{slot}")} potential = {{ always = yes }} tooltip = {n("bonus_tt")} }}')
    row+=f'iconType = {{ name = "{n("bonus_pending")}" scripted = yes spriteType = "GFX_rip_church_ro_myth_veil" position = {{ x={HC_BONUS_X} y={HC_BONUS_Y} }} alwaystransparent = yes }}'
    defs.append(f'custom_icon = {{ name = {n("bonus_pending")} potential = {{ NOT = {{ {done} }} }} }}')
    for slot in range(2):
        row+=f'iconType = {{ name = "{n(f"bonus_active_{slot}")}" scripted = yes spriteType = "GFX_rip_church_policy_active" position = {{ x={HC_BONUS_X+slot*HC_BONUS_SLOT} y={HC_BONUS_Y} }} scale = {HC_SLOT_SCALE} alwaystransparent = yes }}'
        defs.append(f'custom_icon = {{ name = {n(f"bonus_active_{slot}")} potential = {{ {done} }} }}')
    return card(n('row'),34,HC_TOP+i*HC_PITCH,407,HC_ROW_H,row)

holy_cities=art('rip_ro_holy_cities_header','GFX_rip_church_window_banner',18,19,0.94)
holy_cities+=text('rip_ro_holy_cities_heading',28,35,w=419,h=24,font='vic_22',align='center',tip=False)
holy_cities+=text('rip_ro_holy_cities_intro',44,68,w=387,h=38,font='vic_18',align='center',tip=False)
holy_cities=section(holy_cities,'rip_ro_holy_cities_sites_title',110,tip=False)
for i,(key,province,effects) in enumerate(HOLY_CITIES):
    holy_cities+=holy_city_row(i,key,province,effects)+'\n'
holy_cities+=text('rip_ro_holy_cities_footer',34,452,w=407,h=38,font='vic_18',align='center',tip=False)
holy_cities+=button('rip_ro_holy_cities_close',125,494,
                    'has_country_flag = rip_ro_holy_city_register_open',
                    'clr_country_flag = rip_ro_holy_city_register_open',
                    potential='has_country_flag = rip_ro_holy_city_register_open',
                    sprite='GFX_standard_button_224',
                    label='rip_ro_holy_cities_close',
                    tooltip='rip_ro_holy_cities_close_tt')

# ---------------------------------------------------------------------------
# Layout grid for the three Union pages. Window-local pixels; the inner surface
# is x13..462 / y13..647 and every symmetric element mirrors about x=237.5.
#   content box   x34..441 (CW=407): a 21px gutter to the surface on both sides
#   two columns   x34..232 and x243..441 (COL_W=198, 11px gutter, centres 133/342);
#                 the right column is the left one translated by COL_DX=209
#   text rows     12px inset inside the content box: 383px wide, centred on 237.5
#   Even-width sprites (tabs, 58px slots, the 224px row button) centre on 237, half a
#   pixel left of the 475px window's axis: unavoidable with integer positions.
CX,CW=34,407
COL_W,COL_DX=198,209
PAD=12
BODY_TOP=154          # first section banner, identical on every page: gold rail line (y=140) + 14, the same gap as between sections
BODY_DY=41            # banner top -> first row: 29 visible banner rows + 12
SEC_GAP=14            # last row -> next banner
# Two button widths, chosen by the container, never by the label:
#   column action  button_type_8 189x31, inside a 198px column (x+4); clear text area ~155px
#   row action     GFX_standard_button_224 224x32, centred in the 407px content box (x+91 = abs 125, centre 237); clear text area ~190px
BTN='button_type_8'
BTN_W=189
BTN_COL_X=(COL_W-BTN_W)//2     # 4
BTN_ROW='GFX_standard_button_224'
BTN_ROW_W=224
BTN_ROW_X=(CW-BTN_ROW_W)//2     # 91

# ---- Union -----------------------------------------------------------------
gc=church_header('', 'union')
y=BODY_TOP
gc=section(gc,'rip_church_gui_status_title',y,tip=False); y+=BODY_DY
status=text('rip_church_gui_communion_cell',0,0,w=COL_W,h=36,align='center')
status+=text('rip_church_gui_rite_cell',COL_DX,0,w=COL_W,h=36,align='center')
# One row on the window axis: the two counts are one fact (guarantees by faith) and the
# row carries its own tooltip, so it must stay hit-testable.
status+=text('rip_church_gui_count_value',PAD,46,w=383,h=18,align='center')
gc+=card('rip_church_status_card',CX,y,CW,64,status); y+=64+SEC_GAP

gc=section(gc,'rip_church_gui_institutions_title',y,tip=False); y+=BODY_DY
# One cell template for both institutions: the 58px slot and its 72px label form a
# group centred in the 198px column; button and state line share the column centre.
SLOT_X,LABEL_X,LABEL_W=17,97,84
synod=framed('rip_church_synod_symbol','GFX_rip_church_gc_privileges',SLOT_X,0)
synod+=text('rip_church_gui_slot_state',LABEL_X,11,w=LABEL_W,h=36,align='left')
defs.append('custom_icon = { name = rip_church_synod_active_frame potential = { rip_church_gc_has_privilege = yes } tooltip = rip_church_gui_synod_active_tt }')
synod+='iconType = { name = "rip_church_synod_active_frame" scripted = yes spriteType = "GFX_rip_church_policy_active" position = { x='+str(SLOT_X)+' y=0 } scale = 1.2 alwaystransparent = yes }'
synod+=button('rip_church_gc_native_privileges_button',BTN_COL_X,74,'religion = greek_catholic','rip_church_gc_open_synod_effect = yes',sprite=BTN)
synod+=text('rip_church_gui_synod_active',0,109,w=COL_W,h=36,align='center')
gc+=card('rip_church_synod_card',CX,y,COL_W,145,synod)
policy=framed('rip_church_policy_symbol','GFX_rip_church_gc_ecumenism',SLOT_X,0)
policy+=text('rip_church_gui_ecumenism_state',LABEL_X,11,w=LABEL_W,h=36,align='left')
# The check/cross sits on the slot's bottom-right corner, as on the devotional icons.
policy+=state_badge('rip_church_ecumenism_status',SLOT_X+51,51,'OR = { has_country_flag = rip_church_ecumenical rip_church_can_ecumenism = yes }','rip_church_gui_ecumenism_reason_tt',scale=0.9)
policy+=button('rip_church_gui_ecumenism',BTN_COL_X,74,'rip_church_can_ecumenism = yes','rip_church_achieve_ecumenism_effect = yes',sprite=BTN)
policy+=text('rip_church_gui_ecumenism_reason',0,109,w=COL_W,h=36,align='center')
gc+=card('rip_church_ecumenism_card',CX+COL_DX,y,COL_W,145,policy); y+=145+SEC_GAP

gc=section(gc,'rip_church_gc_icons_title',y,feature=True,tip=False); y+=BODY_DY
icons=''
for i,(key,sprite) in enumerate((
    ('liturgy','GFX_rip_church_gc_icon_liturgy'),
    ('learning','GFX_rip_church_gc_icon_learning'),
    ('charity','GFX_rip_church_gc_icon_charity'),
)):
    x=42+i*126
    feature_defs.append(f'custom_icon = {{ name = rip_church_gc_icon_{key}_active_frame potential = {{ has_country_modifier = rip_church_gc_icon_{key} }} tooltip = rip_church_gc_icon_{key}_button_tt frame = {{ number = 1 trigger = {{ always = yes }} }} }}')
    icons+=art(f'rip_church_gc_icon_{key}_slot','GFX_rip_church_policy_slot',x,0,1.2)
    icons+=feature_button(f'rip_church_gc_icon_{key}_button',x,0,
        f'rip_church_gc_can_activate_icon_{key} = yes',
        f'rip_church_gc_activate_icon_{key}_effect = yes',sprite='GFX_coptic_blessing_select',scale=1.2)
    icons+=art(f'rip_church_gc_icon_{key}_art',sprite,x+3,3,1)
    icons+=f'iconType = {{ name = "rip_church_gc_icon_{key}_active_frame" scripted = yes spriteType = "GFX_rip_church_policy_active" position = {{ x={x} y=0 }} scale = 1.2 alwaystransparent = yes }}'
    blocked_name=f'rip_church_gc_icon_{key}_blocked'
    feature_defs.append(f'custom_icon = {{ name = {blocked_name} potential = {{ NOT = {{ has_country_modifier = rip_church_gc_icon_{key} }} NOT = {{ rip_church_gc_can_activate_icon_{key} = yes }} }} tooltip = rip_church_gc_icon_{key}_button_tt }}')
    icons+=f'iconType = {{ name = "{blocked_name}" scripted = yes spriteType = "GFX_text_no" position = {{ x={x+51} y=51 }} scale = 0.9 }}'
    icons+=feature_text(f'rip_church_gc_icon_{key}_state',x-25,73,w=120,h=40,font='vic_18',align='center')
gc+=card('rip_church_devotional_card',CX,y,CW,121,icons)

# ---- Community rights register (legacy route, third page of the same window) --
parishes=church_header('', 'parishes')
y=BODY_TOP
parishes=section(parishes,'rip_church_gui_parish_list_title',y); y+=BODY_DY
register=text('rip_church_gui_register_columns',PAD,0,w=383,h=20,font='vic_18',tip=False)
register+=text('rip_church_gui_parish_empty_state',PAD,28,w=383,h=108,font='vic_18',align='center')
register+=text('rip_church_gui_recognition_cost',PAD,144,w=383,h=72,font='vic_18',align='center',tip=False)
register+=text('rip_church_gui_recognition_reason',PAD,224,w=383,h=36,font='vic_18',align='center',tip=False)
register+=button('rip_church_gui_recognize_parish',BTN_ROW_X,268,'always = no','rip_church_gui_open_parishes_effect = yes',sprite=BTN_ROW)
parishes+=card('rip_church_register_card',CX,y,CW,300,register)

# ---- Curia -------------------------------------------------------------------
curia=church_header('', 'curia')
y=BODY_TOP
curia=section(curia,'rip_church_gc_curia_heading',y,tip=False); y+=BODY_DY
# Same cell template as the Union institutions: icon, then a left-aligned label
# whose left edge never moves; the 32px shield group is centred in its 198px column.
SH_X,SH_LABEL_X,SH_LABEL_W=22,64,112
see=shield('rip_church_gc_pope_shield',SH_X,0,'rip_church_gc_rome',
              'has_global_flag = rip_church_gc_rome_known rip_church_gc_rome_present = yes','GFX_shield_small')
see+=feature_text('rip_church_gc_curia_note',SH_LABEL_X,0,w=SH_LABEL_W,h=54,font='vic_18',align='left')
see+=shield('rip_church_gc_controller_shield',COL_DX+SH_X,0,'rip_church_gc_controller',
            'has_global_flag = rip_church_gc_controller_known event_target:rip_church_gc_controller = { is_papal_controller = yes }','GFX_shield_small')
see+=text('rip_church_gc_controller_readout',COL_DX+SH_LABEL_X,0,w=SH_LABEL_W,h=54,font='vic_18',align='left')
curia+=card('rip_church_see_card',CX,y,CW,54,see); y+=54+SEC_GAP

curia=section(curia,'rip_church_gc_contact_title',y); y+=BODY_DY
# Action group: button, one price/effect line, one state line, all on the axis.
# The check/cross sits 8px right of the button, so it never depends on text width.
BADGE_X=BTN_ROW_X+BTN_ROW_W+8
contact=feature_button('rip_church_gc_deputation_button',BTN_ROW_X,0,
                      'rip_church_gc_can_depute_to_curia = yes',
                      'rip_church_gc_depute_to_curia_effect = yes',
                      sprite=BTN_ROW,label=True)
contact+=state_badge('rip_church_deputation_status',BADGE_X,6,'rip_church_gc_can_depute_to_curia = yes','rip_church_gui_contact_history_tt')
contact+=text('rip_church_gui_contact_cost',PAD,37,w=383,h=20,font='vic_18',align='center')
contact+=text('rip_church_gui_contact_history',PAD,61,w=383,h=36,font='vic_18',align='center')
contact+=feature_button('rip_church_gc_holy_see_gift_button',BTN_ROW_X,105,
                        'rip_church_gc_can_offer_gift_to_holy_see = yes',
                        'rip_church_gc_offer_gift_to_holy_see_effect = yes',
                        sprite=BTN_ROW,label=True)
contact+=state_badge('rip_church_gift_status',BADGE_X,111,'rip_church_gc_can_offer_gift_to_holy_see = yes','rip_church_gc_holy_see_gift_state_tt')
contact+=text('rip_church_gc_holy_see_gift_summary',PAD,142,w=383,h=20,font='vic_18',align='center')
contact+=text('rip_church_gc_holy_see_gift_state',PAD,166,w=383,h=36,font='vic_18',align='center')
curia+=card('rip_church_contact_card',CX,y,CW,202,contact)

# Catholic/Orthodox Union paths remain in their existing events and decisions.
# Do not advertise them through a permanent religion sidebar.
religion_panels=(panel('rip_ro_holy_cities_panel','rip_church_ro_jurisdiction = yes has_country_flag = rip_ro_holy_city_register_open',holy_cities,clean=True)+'\n'+
                panel('rip_church_ro_panel','rip_church_ro_jurisdiction = yes NOT = { has_country_flag = rip_church_ro_window_hidden } NOT = { has_country_flag = rip_ro_holy_city_register_open }',ro,clean=True)+'\n'+
                panel('rip_church_gc_panel','religion = greek_catholic has_country_flag = rip_church_gc_window_open NOT = { has_country_flag = rip_church_gc_curia_view } NOT = { has_country_flag = rip_church_gui_parishes_view }',gc,clean=True)+'\n'+
                panel('rip_church_gc_curia_panel','religion = greek_catholic has_country_flag = rip_church_gc_window_open has_country_flag = rip_church_gc_curia_view NOT = { has_country_flag = rip_church_gui_parishes_view }',curia,clean=True)+'\n'+
                panel('rip_church_gc_parishes_panel','OR = { AND = { religion = greek_catholic has_country_flag = rip_church_gc_window_open } rip_church_union_supporter = yes } has_country_flag = rip_church_gui_parishes_view',parishes,clean=True))
# The Union window opens and closes with the labelled "Union" button under the faith symbol (native
# controls below); it stays closed until the player opens it (rip_church_gc_window_open, 2b1d4ba1).
# A second, cross-shaped toggle beside Defender of the Faith sat on top of that header and has been
# removed. The one custom_button binding is appended with the native controls further down: do not
# add another here, or the engine sees two rip_church_gc_window_toggle bindings with opposite flags.
outputs['interface/RIP_shared_church_panels.gfx']='spriteTypes = {\n'+'\n'.join(insets)+'''
 spriteType = {
  name = "GFX_rip_church_ro_frame"
  textureFile = "gfx/interface/copts_bg.dds"
 }
 spriteType = { name = "GFX_rip_church_policy_slot" textureFile = "gfx/interface/copts_blessing_slot.dds" }
 spriteType = { name = "GFX_rip_church_policy_select" textureFile = "gfx/interface/copts_blessing_slot.dds" effectFile = "gfx/FX/buttonstate.lua" }
 spriteType = { name = "GFX_rip_church_policy_active" textureFile = "gfx/interface/copts_blessing_select_glow.dds" }
 spriteType = { name = "GFX_rip_church_policy_war" textureFile = "gfx/interface/rip_church/ro_banner_war.dds" }
 spriteType = { name = "GFX_rip_church_policy_mercy" textureFile = "gfx/interface/rip_church/ro_banner_mercy.dds" }
 spriteType = { name = "GFX_rip_church_policy_building" textureFile = "gfx/interface/rip_church/ro_banner_building.dds" }
 spriteType = { name = "GFX_rip_church_policy_mission" textureFile = "gfx/interface/rip_church/ro_banner_mission.dds" }
 spriteType = { name = "GFX_rip_church_ro_fervor" textureFile = "gfx/interface/ideas_EU4/monthly_fervor_increase.dds" }
 spriteType = { name = "GFX_rip_church_ro_authority" textureFile = "gfx/interface/ideas_EU4/church_privilege_slots.dds" }
 spriteType = { name = "GFX_rip_church_ro_network" textureFile = "gfx/interface/ideas_EU4/global_trade_power.dds" }
 spriteType = { name = "GFX_rip_church_ro_cycle_arrow" textureFile = "gfx/interface/rip_church/ro_cycle_arrow.dds" }
 spriteType = { name = "GFX_rip_church_gc_privileges" textureFile = "gfx/interface/ideas_EU4/church_privilege_slots.dds" }
 spriteType = { name = "GFX_rip_church_gc_ecumenism" textureFile = "gfx/interface/ideas_EU4/improve_relation_modifier.dds" }
 spriteType = { name = "GFX_rip_church_gc_icon_liturgy" textureFile = "gfx/interface/rip_church/gc_icon_liturgy.dds" }
 spriteType = { name = "GFX_rip_church_gc_icon_learning" textureFile = "gfx/interface/rip_church/gc_icon_learning.dds" }
 spriteType = { name = "GFX_rip_church_gc_icon_charity" textureFile = "gfx/interface/rip_church/gc_icon_charity.dds" }
 spriteType = { name = "GFX_rip_church_gc_capacity_low" textureFile = "gfx/interface/rip_church/gc_archbishop_low.dds" }
 spriteType = { name = "GFX_rip_church_gc_capacity_high" textureFile = "gfx/interface/rip_church/gc_archbishop_high.dds" }
 corneredTileSpriteType = { name = "GFX_rip_church_gc_selector_surface" textureFile = "gfx/interface/copts_blessing_slot.dds" size = { x=82 y=100 } borderSize = { x=8 y=8 } }
 corneredTileSpriteType = { name = "GFX_rip_church_gc_state_surface" textureFile = "gfx/interface/copts_blessing_slot.dds" size = { x=464 y=50 } borderSize = { x=8 y=8 } }
}
'''
# Province ROOT, clicking country FROM. Never allow buttons on somebody else's land.
province=art('rip_church_rite_window_banner','GFX_rip_church_window_banner',18,19,0.94)
province+=text('rip_church_rite_heading',58,35,w=359,h=24,font='vic_22',align='center')
province+=button('rip_church_rite_panel_hide_button',436,2,'owned_by = FROM',
                 'set_province_flag = rip_church_rite_panel_hidden',
                 sprite='GFX_closebutton2',label=False)
province+=card('rip_church_rite_header',34,73,407,30,
               text('rip_church_rite_state',8,8,w=391,h=22,font='vic_18',align='center'))
province=section(province,'rip_church_rite_effects_title',112)
province+=text('rip_church_rite_effects',34,154,w=407,h=54,font='vic_18',align='center')
province+=button('rip_church_recognize_rite_button',125,223,'owned_by = FROM rip_church_can_recognize_rite = yes','rip_church_recognize_rite_effect = yes',potential='NOT = { has_province_flag = rip_church_rite_recognized }')
province+=button('rip_church_revoke_rite_button',125,223,'owned_by = FROM rip_church_can_revoke_rite = yes','rip_church_revoke_rite_effect = yes',potential='has_province_flag = rip_church_rite_recognized')
province+=text('rip_church_rite_note',34,263,w=407,h=54,font='vic_18',align='center')
# Shown only where the action applies or is already in force, not on every owned province.
province_gate='owned_by = FROM FROM = { religion = greek_catholic } OR = { has_province_flag = rip_church_rite_recognized AND = { is_city = yes controlled_by = owner OR = { religion = orthodox religion = russian_orthodox religion = catholic } } }'
prov_panel=panel('rip_church_rite_panel',province_gate+' NOT = { has_province_flag = rip_church_rite_panel_hidden }',province,x=480,y=0)
# Hide state belongs to the selected province. The reopen button sits in the
# state window at the native metropolitan action's position.
defs.append(f'custom_window = {{ name = rip_church_rite_reopen_panel potential = {{ {province_gate} has_province_flag = rip_church_rite_panel_hidden }} }}')
defs.append(f'custom_window = {{ name = rip_church_gc_state_cover potential = {{ {province_gate} has_province_flag = rip_church_rite_panel_hidden }} }}')
prov_state_cover='''windowType = {
 name = "rip_church_gc_state_cover" scripted = yes position = { x=19 y=414 } size = { x=464 y=50 }
 moveable = 0
 iconType = { name = "rip_church_gc_state_surface" spriteType = "GFX_rip_church_gc_state_surface" position = { x=0 y=0 } alwaystransparent = no }
}'''
prov_reopen_button=button('rip_church_rite_panel_show_button',0,0,'owned_by = FROM',
                          'clr_province_flag = rip_church_rite_panel_hidden',
                          sprite='button_type_8')
prov_reopen_panel=f'''windowType = {{
 name = "rip_church_rite_reopen_panel" scripted = yes position = {{ x=156 y=423 }} size = {{ x=189 y=31 }}
 backGround = "" moveable = 0
 {prov_reopen_button}
}}'''

# Retain native widget names and parents for the engine and old saves.
# GC retains the native HC engine widgets. The obsolete Orthodox icon selector
# is covered, while the Synod menu now opens from its institution card.
defs.append('custom_window = { name = rip_church_gc_native_controls potential = { religion = greek_catholic } }')
for level in ('low','high'):
    # Preserve the native sprite/name for Orthodox countries; only GC substitutes art.
    defs.append(f'custom_icon = {{ name = {level}_patriarch_authority potential = {{ NOT = {{ religion = greek_catholic }} }} }}')
    defs.append(f'custom_icon = {{ name = rip_church_gc_capacity_{level}_icon potential = {{ religion = greek_catholic }} tooltip = rip_church_gc_capacity_hover_tt }}')
# The native bar, moving marker and value retain their engine callbacks and tooltip.
# Only the static heading is gated; each custom faith owns a separate heading.
defs.append('custom_text_box = { name = current_patriarch_authority_text potential = { NOT = { religion = greek_catholic } NOT = { rip_church_ro_jurisdiction = yes } } }')
# The native percentage rides the moving marker for both faiths. Only the heading needs a
# Greek Catholic copy: the shared one sits 3px left of the bar centre.
defs.append('custom_text_box = { name = rip_church_gc_capacity_heading potential = { religion = greek_catholic } tooltip = rip_church_authority_heading_tt }')
defs.append('custom_icon = { name = rip_church_ro_selector_symbol potential = { rip_church_ro_jurisdiction = yes } frame = { number = 30 trigger = { always = yes } } }')
defs.append('custom_icon = { name = rip_church_gc_union_symbol potential = { NOT = { has_country_modifier = rip_church_gc_infrastructure } NOT = { has_country_modifier = rip_church_gc_coexistence } } frame = { number = 31 trigger = { always = yes } } }')
for key in ('infrastructure','coexistence'):
    defs.append(f'custom_icon = {{ name = rip_church_gc_synod_{key}_symbol potential = {{ has_country_modifier = rip_church_gc_{key} }} frame = {{ number = 1 trigger = {{ always = yes }} }} }}')
defs.append('custom_button = {\n name = rip_church_gc_window_toggle potential = { religion = greek_catholic } trigger = { religion = greek_catholic }\n effect = { if = { limit = { has_country_flag = rip_church_gc_window_open } clr_country_flag = rip_church_gc_window_open } else = { set_country_flag = rip_church_gc_window_open } } tooltip = rip_church_gc_window_toggle_tt\n}')
native_controls='''windowType = {
 name = "rip_church_gc_native_controls" scripted = yes
 position = { x=0 y=0 } size = { x=280 y=50 } moveable = 0
 instantTextBoxType = { name = "rip_church_gc_capacity_heading" scripted = yes position = { x=53 y=255 } font = "vic_18" text = "rip_church_gc_capacity_heading" maxWidth = 256 maxHeight = 24 format = center }
 iconType = { name = "rip_church_gc_capacity_low_icon" scripted = yes spriteType = "GFX_rip_church_gc_capacity_low" position = { x=54 y=274 } }
 iconType = { name = "rip_church_gc_capacity_high_icon" scripted = yes spriteType = "GFX_rip_church_gc_capacity_high" position = { x=270 y=275 } }
 iconType = { name = "rip_church_gc_selector_cover" spriteType = "GFX_rip_church_gc_selector_surface" position = { x=303 y=232 } alwaystransparent = no }
 iconType = { name = "rip_church_gc_union_symbol" scripted = yes spriteType = "GFX_country_icon_religion" position = { x=319 y=244 } scale = 0.8 alwaystransparent = yes }
 iconType = { name = "rip_church_gc_synod_infrastructure_symbol" scripted = yes spriteType = "GFX_rip_church_gc_privileges" position = { x=319 y=244 } scale = 0.8 alwaystransparent = yes }
 iconType = { name = "rip_church_gc_synod_coexistence_symbol" scripted = yes spriteType = "GFX_rip_church_gc_ecumenism" position = { x=319 y=244 } scale = 0.8 alwaystransparent = yes }
'''+'guiButtonType = { name = "rip_church_gc_window_toggle" scripted = yes position = { x=304 y=300 } Orientation = "LEFT" pdx_tooltip = "rip_church_gc_window_toggle_tt" quadTextureSprite = "GFX_standard_button_71" buttonText = "rip_church_gc_window_toggle" buttonFont = "vic_18" }'+'\n}\n'

# Replace the empty native selector with a working route to the policy pane.
# Keep the engine-owned controls underneath, just as for the Union selector.
defs.append('custom_window = { name = rip_church_ro_native_controls potential = { rip_church_ro_jurisdiction = yes } }')
defs.append('custom_text_box = { name = rip_church_ro_authority_label potential = { rip_church_ro_jurisdiction = yes } tooltip = rip_church_ro_authority_label_tt }')
ro_native_controls='''windowType = {
 name = "rip_church_ro_native_controls" scripted = yes
 position = { x=0 y=0 } size = { x=280 y=50 } moveable = 0
 instantTextBoxType = { name = "rip_church_ro_authority_label" scripted = yes position = { x=50 y=255 } font = "vic_18" text = "rip_church_ro_authority_label" maxWidth = 256 maxHeight = 24 format = center }
 iconType = { name = "rip_church_ro_selector_cover" spriteType = "GFX_rip_church_gc_selector_surface" position = { x=303 y=232 } alwaystransparent = no }
 iconType = { name = "rip_church_ro_selector_symbol" scripted = yes spriteType = "GFX_country_icon_religion" position = { x=322 y=244 } scale = 0.65625 alwaystransparent = yes }
'''+button('rip_church_ro_window_toggle',304,300,'rip_church_ro_jurisdiction = yes',
           'if = { limit = { has_country_flag = rip_church_ro_window_hidden } clr_country_flag = rip_church_ro_window_hidden } else = { set_country_flag = rip_church_ro_window_hidden }',
           sprite='GFX_standard_button_71')+'\n}\n'
def attach(file,host,body):
    s=vanilla_interface(file)
    if s is None:
        print('SKIP: vanilla '+file+' unavailable; the committed file is left unchanged')
        return
    if file=='provinceview.gui' and GAME is not None:
        # Vanilla notes that read as dead script or bare TODOs; say what they mean.
        # (Skipped without an install: the committed file already carries the result.)
        placeholder='#Placeholder, real sprite is decided by game (based on button name).'
        assert s.count(placeholder)==25, 'Re-audit vanilla sprite placeholders'
        s=s.replace(placeholder,'# The engine picks the real sprite from the button name; this one only stands in for it.')
        divider='\n#\t\ticonType =\n#\t\t{\n#\t\t\tname ="native_building_divider"\n#\t\t\tspriteType = "GFX_native_building_divider"\n#\t\t\tposition = { x= 10 y = 49 }\n#\t\t}\n'
        assert s.count(divider)==1, 'Re-audit vanilla retired divider'
        s=s.replace(divider,'\n')
        orient='\t\t\t#Orientation = "LOWER_LEFT"\n'
        assert s.count(orient)==2, 'Re-audit vanilla orientation note'
        s=s.replace(orient,'')
    if file=='provinceview.gui':
        # Keep the native sprite fields and document the engine binding once.
        sprite_note = ' #Placeholder, real sprite is decided by game (based on button name).'
        assert s.count(sprite_note) == 25, 'Re-audit native building sprite comments'
        s = s.replace(sprite_note, '')
        buildings_host = '\t\tname = "new_buildings_entry2"'
        assert s.count(buildings_host) == 1, 'Re-audit the native buildings window'
        s = s.replace(
            buildings_host,
            '\t\t# EU4 selects each building sprite by the name of its checkbox.\n' + buildings_host,
        )
        trade_post_note = '\t\t\t#TODO make a nice button\n'
        assert s.count(trade_post_note) == 1, 'Re-audit the native trade post button comment'
        s = s.replace(trade_post_note, '')
        # The native edict window has no orientation override.
        inactive_orientation = '\t\t\t#Orientation = "LOWER_LEFT"\n\n\t\t\ticonType =\n\t\t\t{\n\t\t\t\tname ="edicts_bg"'
        assert s.count(inactive_orientation) == 1, 'Re-audit the native edict window'
        s = s.replace(inactive_orientation, inactive_orientation.split('\n', 1)[1])
        # State is a documented province-scoped host. Cover the native row only
        # for GC, preserving the engine-managed Orthodox button and callback.
        state_name=re.search(r'name\s*=\s*"state_window"',s)
        state_start=s.rfind('windowType',0,state_name.start())
        state_end=matching_brace(s,s.index('{',state_start))
        s=s[:state_end].rstrip()+'\n'+prov_state_cover+'\n'+prov_reopen_panel+'\n\t\t'+s[state_end:]
    if file=='countryreligionview.gui':
        # Remove inactive native widget examples and overrides from the generated host.
        inactive_examples = (
            (
                "#\t\t\t\tscale = 0.75\n",
                5,
            ),
            (
                "\t\t#\ticonType =\n"
                "\t\t#\t{\n"
                "\t\t#\t\tname =\"protestant_aspects_frame_bg\"\n"
                "\t\t#\t\tspriteType = \"GFX_country_religion_view_protestant_bg\"\n"
                "\t\t#\t\tposition = { x= 3 y = -44 }\n"
                "\t\t#\t}\n",
                1,
            ),
            (
                "\t\t\t# iconType =\n"
                "\t\t\t# {\n"
                "\t\t\t# \tname = \"fervor_bg\"\n"
                "\t\t\t# \tspriteType = \"GFX_country_religion_view_fervor_bg\"\n"
                "\t\t\t# \tposition = { x = 6 y = -63 }\n"
                "\t\t\t# \tOrientation = \"UPPER_LEFT\"\n"
                "\t\t\t# }\n",
                1,
            ),
            (
                "#\t\t\tbuttonText = \"TIME\"\n"
                "#\t\t\tbuttonFont = \"vic_18\"\n",
                1,
            ),
            (
                "\t#\t\tscale = 0.75\n",
                2,
            ),
            (
                "\t\t\t\t#position = { x= -39 y = -310 }\n",
                3,
            ),
        )
        for example, expected in inactive_examples:
            allowed_counts = (expected,) if GAME is not None else (0, expected)
            assert s.count(example) in allowed_counts, 'Re-audit inactive native religion widgets'
            s = s.replace(example, '')
        # The native province list reserves only 135px for names. A long
        # Muscovite name such as "Starodub Ryapolovskiy" wraps by one pixel
        # and collides vertically with the adjacent Yuriev row. The next
        # column begins at x=162, so 140px still leaves a safe gutter.
        list_name=re.search(r'name\s*=\s*"countryreligionview_provincelistitem"',s)
        assert list_name, 'native province-list row is missing'
        list_start=s.rfind('windowType',0,list_name.start())
        list_open=s.index('{',list_start)
        list_end=matching_brace(s,list_open)
        list_block=s[list_start:list_end+1]
        name_field=re.search(r'name\s*=\s*"name"',list_block)
        assert name_field, 'native province-name cell is missing'
        name_start=list_block.rfind('instantTextBoxType',0,name_field.start())
        name_open=list_block.index('{',name_start)
        name_end=matching_brace(list_block,name_open)
        name_widget=list_block[name_start:name_end+1]
        updated_name_widget,changed=re.subn(r'\bmaxWidth\s*=\s*135\b','maxWidth = 140',name_widget,count=1)
        # Without an install the committed file is the source and already carries 140.
        assert changed==1 or re.search(r'\bmaxWidth\s*=\s*140\b',name_widget), 'native province-name width changed; review the layout before regenerating'
        list_block=list_block[:name_start]+updated_name_widget+list_block[name_end+1:]
        s=s[:list_start]+list_block+s[list_end+1:]
        for level in ('low','high'):
            s=re.sub(r'(name\s*=\s*"'+level+r'_patriarch_authority")(?!\s*scripted)',r'\1 scripted = yes',s)
        # Preserve the vanilla Orthodox name, text and geometry. No RIP resource
        # tooltip on the native frame: GC/RO details belong to their own headings.
        s=s.replace('name = "current_patriarch_authority_text"',
                    'name = "current_patriarch_authority_text" scripted = yes')
        s=re.sub(r'(text = "CURRENT_PATRIARCH_AUTHORITY")[ \t]+', r'\1', s)
        native_name=re.search(r'name\s*=\s*"orthodox_specific_window"',s)
        native_start=s.rfind('windowType',0,native_name.start())
        native_end=matching_brace(s,s.index('{',native_start))
        s=s[:native_end].rstrip(' \t')+'\n# RIP resource hover and functional replacements for retired native selectors.\n'+native_controls+native_anchors(ro_native_controls)+s[native_end:]
    name=re.search(r'name\s*=\s*"'+re.escape(host)+r'"',s)
    assert name, host
    start=s.rfind('windowType',0,name.start())
    opening=s.index('{',start); end=matching_brace(s,opening)
    outputs['interface/'+file]=s[:end]+'\n# RIP church custom controls, descendants of the supported host.\n'+body+'\n'+s[end:]
# Explicit local anchors; scripted tooltip remains the authoritative dynamic
# binding. pdx_tooltip also covers the native GUI hover path.
def native_anchors(source):
    def anchor(m):
        name=m[2]
        tip='' if name in NO_TIP or name.endswith('_panel') else ' pdx_tooltip = "'+name+'_tt"'
        # This replacement shares the native Select button's host and offsets.
        orientation='LEFT' if name=='rip_church_ro_window_toggle' else 'UPPER_LEFT'
        return m[1]+' Orientation = "'+orientation+'"'+tip
    source=re.sub(r'(name = "([^"]+)" scripted = yes position = \{[^}]+\})',anchor,source)
    source=re.sub(r'(position = \{[^}]+\})( scale =)',r'\1 Orientation = "UPPER_LEFT"\2',source)
    return source
attach('countryreligionview.gui','countryreligionview',native_anchors(religion_panels))
attach('provinceview.gui','province_window',prov_panel)
outputs['common/custom_gui/RIP_church_controls.txt']='# ROOT/FROM contracts follow common/custom_gui/example.txt in EU4 1.37.\n'+'\n'.join(defs)+'\n'
outputs['common/custom_gui/RIP_church_gc_features.txt']='# Greek Catholic icons and non-electoral Curia diplomacy.\n'+'\n'.join(feature_defs)+'\n'
for path,content in outputs.items():
    assert brace_error(content) is None, (path, brace_error(content))
    if path.endswith(".gui"):
        assert not re.search(r"(?m)^\s*custom_(?:button|window|icon|text_box)\s*=",content), path
stale=[]
for path,s in outputs.items():
    target=ROOT/path
    if not target.exists() or target.read_text(encoding='utf-8')!=s:
        stale.append(path)
        if not args.check:
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(s,encoding='utf-8',newline='\r\n')
print(('STALE' if args.check and stale else 'GENERATED')+f': {len(defs)} scripted UI bindings, {len(stale)} files')
if args.check and stale: sys.exit(1)
