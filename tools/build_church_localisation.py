"""Generate church UI localisation and fallback strings; no claim of translated fallback text."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from custom_localization_layout import split_custom_localization
from generated_localisation import render_localisation
from decimal import Decimal
import json,argparse,re
ROOT=Path(__file__).resolve().parents[1]
# The province action GUARANTEES another confessional community its rights
# (rite, clergy, local church jurisdiction). It is not that community accepting
# the Union. Player-visible name: 'Guarantee community rights'. Internal ids
# keep the older 'recognize' spelling on purpose: the province flag
# rip_church_rite_recognized lives in savegames, and modifiers, effects,
# triggers and GUI widgets are named after it.
# Numbers: common/event_modifiers/RIP_church_redesign_modifiers.txt (rip_church_rite,
# _favoured, _ecumenical, _revoked) and common/scripted_effects/rip_church_union_effects.txt
# (1 ADM per development; 3650-day revoke lock). Net on a guaranteed province:
# normal -2.5 unrest / -15% tax / -20% manpower; ecumenical -3 / -10% / -15%.
RITE_KEEPS='The province keeps its religion; it is not converted and does not enter the Union.'
RITE_MODEL=('This provincial charter records administrative protection for the community\'s clergy and customs, '
            'rather than an exact canonical parish status or voluntary assent to the Union.')
RITE_INTERPRETATION=('The tax and manpower reductions reflect the crown\'s administrative compromise in protecting local arrangements '
                     'and autonomy, not a penalty upon another faith.')
RITE_TERMS=('Costs 1 ADM per development and lasts at least ten years. Unrest falls by 2, plus 0.5 from the protected local tradition; '
            'local tax falls by 15% and manpower by 20%. '+RITE_INTERPRETATION+
            ' After the ecumenical settlement: unrest -3, tax -10%, manpower -15%.')
COMMUNITIES_TT=('Communities whose rights we guarantee, Orthodox and Catholic. '
                'These provincial tallies trace royal charters of protection rather than exact canonical parish status '
                'or voluntary assent to the Union.')
RITE_REVOKE=('No refund. The province gains +3 unrest for ten years. Revoking counts as forced integration, which invites Orthodox '
             'backlash and bars the ecumenical settlement for ten years.')
# Requirements: rip_church_can_ecumenism. Benefits: rip_church_rite_ecumenical vs
# rip_church_rite_favoured, and rip_church_opinion_gc_ecumenical (+15, mutual, no decay).
ECUMENISM_REQUIRES=('Requires twenty years of union, no forced integration in the last ten, stability +2, peace, '
                    'guaranteed community rights in an Orthodox and in a Catholic province, and an Orthodox ally with opinion +100. '
                    'Muscovite Orthodox provinces and states do not count.')
ECUMENISM_BENEFITS=('In every province with guaranteed rights the extra unrest reduction rises from 0.5 to 1 and the tax and levy '
                    'penalties shrink by 5 points each (net unrest -3, tax -10%, levies -15%). '
                    'This is a limited diplomatic and local administrative settlement between Orthodox and Catholic communities, not a restoration of full ecclesial communion. '
                    'Its +15 is diplomatic goodwill only: Orthodox and Catholic states gain +15 mutual opinion. Russian Orthodox states are excluded. '
                    'The settlement costs nothing and is not withdrawn once concluded.')
ECUMENISM_TT='A limited diplomatic and local administrative settlement between Orthodox and Catholic communities.\\n'+ECUMENISM_REQUIRES+'\\n'+ECUMENISM_BENEFITS
ECUMENISM_DESC=('Conclude a limited diplomatic and local administrative settlement between the Orthodox and Catholic communities once community rights are guaranteed in both '
                'and the historical and diplomatic conditions are met. It deepens every guarantee. Its +15 is diplomatic goodwill only: Orthodox and Catholic states gain +15 mutual opinion. Russian Orthodox states are excluded. '
                'It is not a restoration of full ecclesial communion.')
# Province panel: rip_church_recognize_rite_button tooltip (custom_button), then the help block under the buttons.
RITE_BUTTON_TT=("Grant a provincial charter guaranteeing the rights of this province's Orthodox or Catholic community. "
                +RITE_MODEL+' '+RITE_KEEPS+' '+RITE_TERMS)
# On-panel text (Main_14, 440 x 150 px, at most ten lines even at 7 px per character): the essentials only.
RITE_HELP=("Provincial charter: not exact canonical parish status or voluntary assent to the Union. The province keeps its faith, and no conversion is implied. "
           "Costs §Y1 ADM per development§! and lasts at least 10 years. "
           "Unrest -2 (-0.5 from protected tradition), tax -15%, manpower -20%, with no religious-unity penalty "
           "(fiscal concessions to local autonomy, not a penalty on another faith). "
           "After ecumenical settlement: unrest -3, tax -10%, manpower -15%. Revoke: +3 unrest for 10 years.")
# Hover text on that block: the details.
RITE_HELP_TT=(RITE_MODEL+'\\n\\n'+RITE_KEEPS+'\\n\\nWhile the guarantee stands, Union backlash events and Muscovite missionary networks skip the province. '
              'The ecumenical settlement deepens it to unrest -3, tax -10% and levies -15%. '
              'It lapses if the owner leaves the Union or the province changes faith.\\n\\n'
              'The Union window counts Orthodox and Muscovite Orthodox provinces as Orthodox, and Catholic provinces as Catholic. '
              'Only a Greek Catholic owner can guarantee rights.')
DATA={
  "greek_catholic_religion_desc": "An Eastern Catholic confession embracing several distinct Ruthenian and Carpathian union traditions in communion with Rome, rather than a single church institution. Brest, Uzhhorod, Peremyshl, Lviv and Lutsk kept varied local histories, chronologies and jurisdictions. Invoking the Council of Florence of 6 July 1439 offers a precedent for early reconciliation with Rome, distinct from the later Union of Brest in 1596. Their hierarchies retain internal authority, represented by Patriarch Authority. The Curia panel records diplomatic relations only.",
  "rip_church_close": "Close",
  "rip_church.2.t": "Moscow and the Third Rome",
  "rip_church.2.d": "Writers at the Muscovite court describe Moscow as a guardian of the Orthodox inheritance. Their teaching leaves the creed unchanged and does not end communion with the eastern patriarchates. Universal jurisdiction would require a separate, deliberate claim.",
  "rip_church.2.a": "Cultivate the Third Rome ideal",
  "rip_church.2.b": "Emphasize our place among the Orthodox churches",
  "rip_church.3.t": "A Recognized Patriarchate",
  "rip_church.3.d": "The ecclesiastical settlement recognizes our patriarchate within the wider Orthodox communion. Moscow accepts its place after the four ancient eastern patriarchates. Our centralized church remains a distinct political institution; recognition does not abolish its internal responsibilities.",
  "rip_church.5.t": "The Florentine Legacy Reaffirmed",
  "rip_church.5.d": "Our settlement draws on the Council of Florence of 1439 as a precedent, though the union made there was never generally accepted. Rather than establishing a single unified hierarchy like the later Union of Brest in 1596, it keeps the Byzantine rite and its bishops intact while entering into communion with Rome. Integration proceeds province by province; a royal charter secures community rights. The canonical standing of each parish is still to be settled, and not all have agreed to the union.",
  "rip_church.6.t": "The Institutions of Communion",
  "rip_church.6.d": "The Eastern hierarchy keeps its own institutions. A local synod may establish infrastructure or an agreement of coexistence. The Curia panel records Rome and permits a diplomatic audience; it grants no electoral rights or numerical standing.",
  "rip_church_recognition_refuse": "Claim an independent universal church",
  "rip_church_mission_network": "Missionary Network",
  "rip_church_ro_heading": "THE MUSCOVITE CHURCH\\n[Root.GetChurchROStatus]",
  "rip_church_gc_heading": "THE UNION OF THE CHURCHES",
  "rip_church_gc_resources": "Eastern hierarchy: [Root.rip_church_pa_display.GetValue]% authority",
  "rip_church_gc_help": "Patriarchal Authority belongs to the Eastern hierarchy. Local synodal institutions are separate from diplomatic contact with Rome. Guarantee community rights from an owned province's panel.",
  "rip_church_gc_privilege_state": "Active settlement: [Root.GetChurchPrivilege]",
  "rip_church_reconcile_button": "Negotiate reconciliation",
  "rip_church_privileges_button": "Church privileges",
  "rip_church_ecumenism_button": "Conclude ecumenical settlement",
  "rip_church_gc_infrastructure_button": "Eastern foundations",
  "rip_church_gc_coexistence_button": "Agreement of coexistence",
  "rip_church_rite_heading": "COMMUNITY RIGHTS",
  "rip_church_rite_state": "[Root.GetChurchRiteBadge]",
  "rip_church_rite_help": RITE_HELP,
  "rip_church_recognize_rite_button": "Guarantee community rights",
  "rip_church_revoke_rite_button": "Revoke community rights",
  "rip_church_rite_affordable_tt": "We hold 1 ADM for every point of development in this province.",
  "rip_church_ro_unrecognized": "Unrecognized autocephaly",
  "rip_church_ro_provisional": "Patriarchate founded; council confirmation pending",
  "rip_church_ro_recognized": "Recognized patriarchate in Orthodox communion",
  "rip_church_ro_schismatic": "Third Rome outside communion",
  "rip_church_ro_reconciling": "Reconciliation under negotiation",
  "rip_church_none": "None",
  "rip_church_rite_recognized": "Community rights are guaranteed in this province by royal charter. Neither canonical parish status nor voluntary assent to the Union is implied; the province keeps its faith.",
  "rip_church_rite_unrecognized": "Community rights are not guaranteed in this province.",
  "rip_church_reconcile_button_tt": "Costs 100 DIP and 20 Authority. Negotiations last at least five years and conclude at peace with stability 1. Universal claims are renounced; internal discontent lasts ten years.",
  "rip_church_ecumenism_button_tt": ECUMENISM_TT,
  "rip_church_recognize_rite_button_tt": RITE_BUTTON_TT,
  "rip_church_revoke_rite_button_tt": "After at least ten years, revoke the guarantee. "+RITE_REVOKE,
  "rip_church_gc_infrastructure_button_tt": "The local synod's infrastructure decision costs Patriarchal Authority and ducats and lasts ten years.",
  "rip_church_gc_coexistence_button_tt": "The local synod's agreement of coexistence costs Patriarchal Authority and ducats and lasts ten years.",
  "rip_church_request_recognition_title": "Seek recognition of our patriarchate",
  "rip_church_request_recognition_desc": "Seek recognition within the wider Orthodox communion from 1589. Delay leaves the question open; rejection establishes a deliberate schism. Constantinople need not be an independent state.",
  "rip_church_reconcile_title": "Reconcile with the eastern patriarchates",
  "rip_church_reconcile_desc": "Open envoys to the ancient Eastern sees to mend our canonical breach and renounce universal supremacy claims. Reconciliation restores regional church harmony at the price of domestic unrest.",
  "rip_church_florence_title": "Invoke the Florentine Precedent",
  "rip_church_florence_desc": "Look back to the union of 6 July 1439 at Florence as a precedent for early communion with Rome, distinct from the later Union of Brest in 1596. Envoys sound out our bishops and Roman legates; the Eastern hierarchy keeps its rite while Catholic patrons retain their state religion.",
  "rip_church_sponsor_union_title": "Sponsor an Eastern Catholic union",
  "rip_church_sponsor_union_desc": "Support an Eastern Catholic union without changing the state religion of a Catholic crown. Under this settlement an Orthodox province enters communion with Rome and keeps its Eastern rite, but receives no charter of community rights.",
  "rip_church_ecumenism_title": "Conclude the ecumenical settlement",
  "rip_church_ecumenism_desc": ECUMENISM_DESC,
  "rip_church_icon_war_button": "Military Intercession",
  "rip_church_icon_mercy_button": "Mercy",
  "rip_church_icon_building_button": "Church Building",
  "rip_church_icon_mission_button": "Apostolic Mission",
  "rip_church_ro_heading_tt": "THE MUSCOVITE CHURCH\\n[Root.GetChurchROStatus]",
  "rip_church_gc_heading_tt": "THE UNION OF THE CHURCHES",
  "rip_church_gc_resources_tt": "The displayed authority belongs to the Eastern hierarchy; it is not a Curia resource.",
  "rip_church_gc_help_tt": "Local synod decisions and diplomatic contact with Rome are separate. Guarantee community rights from an owned province's panel.",
  "rip_church_gc_privilege_state_tt": "Active settlement: [Root.GetChurchPrivilege]",
  "rip_church_rite_state_tt": "[Root.GetChurchRiteStatus]",
  "rip_church_rite_help_tt": RITE_HELP_TT,
  "rip_church_icon_war": "icon war",
  "desc_rip_church_icon_war": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_icon_mercy": "icon mercy",
  "desc_rip_church_icon_mercy": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_icon_building": "icon building",
  "desc_rip_church_icon_building": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_icon_mission": "icon mission",
  "desc_rip_church_icon_mission": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_high": "ro high",
  "desc_rip_church_ro_high": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_max": "ro max",
  "desc_rip_church_ro_max": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_high_recognized": "ro high recognized",
  "desc_rip_church_ro_high_recognized": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_max_recognized": "ro max recognized",
  "desc_rip_church_ro_max_recognized": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_schism": "ro schism",
  "desc_rip_church_ro_schism": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_reconciliation_unrest": "reconciliation unrest",
  "desc_rip_church_reconciliation_unrest": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_infrastructure": "gc infrastructure",
  "desc_rip_church_gc_infrastructure": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_coexistence": "gc coexistence",
  "desc_rip_church_gc_coexistence": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_legate": "gc legate",
  "desc_rip_church_gc_legate": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_dynastic": "gc dynastic",
  "desc_rip_church_gc_dynastic": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_prestige": "gc prestige",
  "desc_rip_church_gc_prestige": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_rite": "rite",
  "desc_rip_church_rite": "Our Greek Catholic government guarantees this community's rights by royal charter, distinct from exact canonical status or voluntary assent to the Union. "+RITE_KEEPS+" Lasts at least ten years. "+RITE_INTERPRETATION,
  "rip_church_rite_favoured": "rite favoured",
  "desc_rip_church_rite_favoured": "The guarantee of community rights also protects local tradition: a further -0.5 unrest. Replaced by the ecumenical accommodation once the ecumenical settlement is concluded; the two never stack.",
  "rip_church_rite_ecumenical": "rite ecumenical",
  "desc_rip_church_rite_ecumenical": "The ecumenical settlement deepens the guarantee: -1 unrest instead of -0.5, and the tax and levy penalties of the guarantee shrink by 5 points each. Replaces the protected local tradition.",
  "rip_church_rite_revoked": "rite revoked",
  "desc_rip_church_rite_revoked": "The guarantee of community rights was revoked: +3 unrest for ten years.",
  "rip_church_gc_roman_resistance": "gc roman resistance",
  "desc_rip_church_gc_roman_resistance": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_conversion_resistance": "conversion resistance",
  "desc_rip_church_conversion_resistance": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_local_see": "gc local see",
  "desc_rip_church_gc_local_see": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_conversion_pressure": "conversion pressure",
  "desc_rip_church_conversion_pressure": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_0": "ro pa country 0",
  "desc_rip_church_ro_pa_country_0": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_0": "gc pa country 0",
  "desc_rip_church_gc_pa_country_0": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_0": "ro pa local 0",
  "desc_rip_church_ro_pa_local_0": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_0": "gc east pa local 0",
  "desc_rip_church_gc_east_pa_local_0": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_0": "gc middle pa local 0",
  "desc_rip_church_gc_middle_pa_local_0": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_0": "gc rome pa local 0",
  "desc_rip_church_gc_rome_pa_local_0": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_1": "ro pa country 1",
  "desc_rip_church_ro_pa_country_1": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_1": "gc pa country 1",
  "desc_rip_church_gc_pa_country_1": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_1": "ro pa local 1",
  "desc_rip_church_ro_pa_local_1": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_1": "gc east pa local 1",
  "desc_rip_church_gc_east_pa_local_1": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_1": "gc middle pa local 1",
  "desc_rip_church_gc_middle_pa_local_1": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_1": "gc rome pa local 1",
  "desc_rip_church_gc_rome_pa_local_1": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_2": "ro pa country 2",
  "desc_rip_church_ro_pa_country_2": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_2": "gc pa country 2",
  "desc_rip_church_gc_pa_country_2": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_2": "ro pa local 2",
  "desc_rip_church_ro_pa_local_2": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_2": "gc east pa local 2",
  "desc_rip_church_gc_east_pa_local_2": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_2": "gc middle pa local 2",
  "desc_rip_church_gc_middle_pa_local_2": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_2": "gc rome pa local 2",
  "desc_rip_church_gc_rome_pa_local_2": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_3": "ro pa country 3",
  "desc_rip_church_ro_pa_country_3": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_3": "gc pa country 3",
  "desc_rip_church_gc_pa_country_3": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_3": "ro pa local 3",
  "desc_rip_church_ro_pa_local_3": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_3": "gc east pa local 3",
  "desc_rip_church_gc_east_pa_local_3": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_3": "gc middle pa local 3",
  "desc_rip_church_gc_middle_pa_local_3": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_3": "gc rome pa local 3",
  "desc_rip_church_gc_rome_pa_local_3": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_4": "ro pa country 4",
  "desc_rip_church_ro_pa_country_4": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_4": "gc pa country 4",
  "desc_rip_church_gc_pa_country_4": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_4": "ro pa local 4",
  "desc_rip_church_ro_pa_local_4": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_4": "gc east pa local 4",
  "desc_rip_church_gc_east_pa_local_4": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_4": "gc middle pa local 4",
  "desc_rip_church_gc_middle_pa_local_4": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_4": "gc rome pa local 4",
  "desc_rip_church_gc_rome_pa_local_4": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_5": "ro pa country 5",
  "desc_rip_church_ro_pa_country_5": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_5": "gc pa country 5",
  "desc_rip_church_gc_pa_country_5": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_5": "ro pa local 5",
  "desc_rip_church_ro_pa_local_5": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_5": "gc east pa local 5",
  "desc_rip_church_gc_east_pa_local_5": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_5": "gc middle pa local 5",
  "desc_rip_church_gc_middle_pa_local_5": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_5": "gc rome pa local 5",
  "desc_rip_church_gc_rome_pa_local_5": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_6": "ro pa country 6",
  "desc_rip_church_ro_pa_country_6": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_6": "gc pa country 6",
  "desc_rip_church_gc_pa_country_6": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_6": "ro pa local 6",
  "desc_rip_church_ro_pa_local_6": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_6": "gc east pa local 6",
  "desc_rip_church_gc_east_pa_local_6": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_6": "gc middle pa local 6",
  "desc_rip_church_gc_middle_pa_local_6": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_6": "gc rome pa local 6",
  "desc_rip_church_gc_rome_pa_local_6": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_7": "ro pa country 7",
  "desc_rip_church_ro_pa_country_7": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_7": "gc pa country 7",
  "desc_rip_church_gc_pa_country_7": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_7": "ro pa local 7",
  "desc_rip_church_ro_pa_local_7": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_7": "gc east pa local 7",
  "desc_rip_church_gc_east_pa_local_7": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_7": "gc middle pa local 7",
  "desc_rip_church_gc_middle_pa_local_7": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_7": "gc rome pa local 7",
  "desc_rip_church_gc_rome_pa_local_7": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_8": "ro pa country 8",
  "desc_rip_church_ro_pa_country_8": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_8": "gc pa country 8",
  "desc_rip_church_gc_pa_country_8": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_8": "ro pa local 8",
  "desc_rip_church_ro_pa_local_8": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_8": "gc east pa local 8",
  "desc_rip_church_gc_east_pa_local_8": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_8": "gc middle pa local 8",
  "desc_rip_church_gc_middle_pa_local_8": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_8": "gc rome pa local 8",
  "desc_rip_church_gc_rome_pa_local_8": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_9": "ro pa country 9",
  "desc_rip_church_ro_pa_country_9": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_9": "gc pa country 9",
  "desc_rip_church_gc_pa_country_9": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_9": "ro pa local 9",
  "desc_rip_church_ro_pa_local_9": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_9": "gc east pa local 9",
  "desc_rip_church_gc_east_pa_local_9": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_9": "gc middle pa local 9",
  "desc_rip_church_gc_middle_pa_local_9": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_9": "gc rome pa local 9",
  "desc_rip_church_gc_rome_pa_local_9": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_10": "ro pa country 10",
  "desc_rip_church_ro_pa_country_10": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_10": "gc pa country 10",
  "desc_rip_church_gc_pa_country_10": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_10": "ro pa local 10",
  "desc_rip_church_ro_pa_local_10": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_10": "gc east pa local 10",
  "desc_rip_church_gc_east_pa_local_10": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_10": "gc middle pa local 10",
  "desc_rip_church_gc_middle_pa_local_10": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_10": "gc rome pa local 10",
  "desc_rip_church_gc_rome_pa_local_10": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_11": "ro pa country 11",
  "desc_rip_church_ro_pa_country_11": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_11": "gc pa country 11",
  "desc_rip_church_gc_pa_country_11": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_11": "ro pa local 11",
  "desc_rip_church_ro_pa_local_11": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_11": "gc east pa local 11",
  "desc_rip_church_gc_east_pa_local_11": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_11": "gc middle pa local 11",
  "desc_rip_church_gc_middle_pa_local_11": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_11": "gc rome pa local 11",
  "desc_rip_church_gc_rome_pa_local_11": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_12": "ro pa country 12",
  "desc_rip_church_ro_pa_country_12": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_12": "gc pa country 12",
  "desc_rip_church_gc_pa_country_12": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_12": "ro pa local 12",
  "desc_rip_church_ro_pa_local_12": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_12": "gc east pa local 12",
  "desc_rip_church_gc_east_pa_local_12": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_12": "gc middle pa local 12",
  "desc_rip_church_gc_middle_pa_local_12": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_12": "gc rome pa local 12",
  "desc_rip_church_gc_rome_pa_local_12": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_13": "ro pa country 13",
  "desc_rip_church_ro_pa_country_13": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_13": "gc pa country 13",
  "desc_rip_church_gc_pa_country_13": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_13": "ro pa local 13",
  "desc_rip_church_ro_pa_local_13": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_13": "gc east pa local 13",
  "desc_rip_church_gc_east_pa_local_13": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_13": "gc middle pa local 13",
  "desc_rip_church_gc_middle_pa_local_13": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_13": "gc rome pa local 13",
  "desc_rip_church_gc_rome_pa_local_13": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_14": "ro pa country 14",
  "desc_rip_church_ro_pa_country_14": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_14": "gc pa country 14",
  "desc_rip_church_gc_pa_country_14": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_14": "ro pa local 14",
  "desc_rip_church_ro_pa_local_14": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_14": "gc east pa local 14",
  "desc_rip_church_gc_east_pa_local_14": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_14": "gc middle pa local 14",
  "desc_rip_church_gc_middle_pa_local_14": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_14": "gc rome pa local 14",
  "desc_rip_church_gc_rome_pa_local_14": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_15": "ro pa country 15",
  "desc_rip_church_ro_pa_country_15": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_15": "gc pa country 15",
  "desc_rip_church_gc_pa_country_15": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_15": "ro pa local 15",
  "desc_rip_church_ro_pa_local_15": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_15": "gc east pa local 15",
  "desc_rip_church_gc_east_pa_local_15": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_15": "gc middle pa local 15",
  "desc_rip_church_gc_middle_pa_local_15": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_15": "gc rome pa local 15",
  "desc_rip_church_gc_rome_pa_local_15": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_16": "ro pa country 16",
  "desc_rip_church_ro_pa_country_16": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_16": "gc pa country 16",
  "desc_rip_church_gc_pa_country_16": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_16": "ro pa local 16",
  "desc_rip_church_ro_pa_local_16": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_16": "gc east pa local 16",
  "desc_rip_church_gc_east_pa_local_16": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_16": "gc middle pa local 16",
  "desc_rip_church_gc_middle_pa_local_16": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_16": "gc rome pa local 16",
  "desc_rip_church_gc_rome_pa_local_16": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_17": "ro pa country 17",
  "desc_rip_church_ro_pa_country_17": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_17": "gc pa country 17",
  "desc_rip_church_gc_pa_country_17": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_17": "ro pa local 17",
  "desc_rip_church_ro_pa_local_17": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_17": "gc east pa local 17",
  "desc_rip_church_gc_east_pa_local_17": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_17": "gc middle pa local 17",
  "desc_rip_church_gc_middle_pa_local_17": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_17": "gc rome pa local 17",
  "desc_rip_church_gc_rome_pa_local_17": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_18": "ro pa country 18",
  "desc_rip_church_ro_pa_country_18": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_18": "gc pa country 18",
  "desc_rip_church_gc_pa_country_18": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_18": "ro pa local 18",
  "desc_rip_church_ro_pa_local_18": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_18": "gc east pa local 18",
  "desc_rip_church_gc_east_pa_local_18": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_18": "gc middle pa local 18",
  "desc_rip_church_gc_middle_pa_local_18": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_18": "gc rome pa local 18",
  "desc_rip_church_gc_rome_pa_local_18": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_19": "ro pa country 19",
  "desc_rip_church_ro_pa_country_19": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_19": "gc pa country 19",
  "desc_rip_church_gc_pa_country_19": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_19": "ro pa local 19",
  "desc_rip_church_ro_pa_local_19": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_19": "gc east pa local 19",
  "desc_rip_church_gc_east_pa_local_19": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_19": "gc middle pa local 19",
  "desc_rip_church_gc_middle_pa_local_19": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_19": "gc rome pa local 19",
  "desc_rip_church_gc_rome_pa_local_19": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_country_20": "ro pa country 20",
  "desc_rip_church_ro_pa_country_20": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_pa_country_20": "gc pa country 20",
  "desc_rip_church_gc_pa_country_20": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_ro_pa_local_20": "ro pa local 20",
  "desc_rip_church_ro_pa_local_20": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_east_pa_local_20": "gc east pa local 20",
  "desc_rip_church_gc_east_pa_local_20": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_middle_pa_local_20": "gc middle pa local 20",
  "desc_rip_church_gc_middle_pa_local_20": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_gc_rome_pa_local_20": "gc rome pa local 20",
  "desc_rip_church_gc_rome_pa_local_20": "An adjustment belonging to the current church settlement; its effects end or change when its conditions cease to apply.",
  "rip_church_opinion_ro_recognized": "ro recognized",
  "rip_church_opinion_ro_unrecognized": "ro unrecognized",
  "rip_church_opinion_ro_schism": "ro schism",
  "rip_church_opinion_gc_catholic_east": "gc catholic east",
  "rip_church_opinion_gc_catholic_middle": "gc catholic middle",
  "rip_church_opinion_gc_catholic_rome": "gc catholic rome",
  "rip_church_opinion_gc_orthodox_east": "gc orthodox east",
  "rip_church_opinion_gc_orthodox_middle": "gc orthodox middle",
  "rip_church_opinion_gc_orthodox_rome": "gc orthodox rome",
  "rip_church_opinion_gc_ecumenical": "gc ecumenical",
  "rip_church_opinion_gc_ro_schism": "gc ro schism",
  "rip_church_opinion_propagation_conflict": "propagation conflict"
}

DATA.update({
    'rip_church_gui_status_title': 'STATUS',
    'rip_church_gui_status_title_tt': 'Status of the Union hierarchy.',
    'rip_church_gui_parishes_title': 'COMMUNITY RIGHTS',
    'rip_church_gui_parishes_title_tt': COMMUNITIES_TT,
    'rip_church_gui_parish_counts':
        'Eastern communities: §Y[Root.rip_church_gui_eastern_parishes.GetValue]§!\\nLatin communities: §Y[Root.rip_church_gui_latin_parishes.GetValue]§!',
    'rip_church_gui_parish_counts_tt':
        'Counts only our provinces and refreshes monthly. Tracks provincial charters of protection rather than exact canonical parish status or voluntary assent to the Union. Guaranteeing rights preserves the province religion; it is not converted and does not enter the Union. Select an owned province to guarantee or revoke its rights.',
    'rip_church_gui_manage_parishes': 'Manage community rights',
    'rip_church_gui_manage_parishes_tt':
        'Open the register of guaranteed community rights. Select an owned province to guarantee or revoke its rights.',
    'rip_church_gui_institutions_title': 'SYNOD',
    'rip_church_gui_active_institution': 'Institution: §H[Root.GetChurchPrivilege]§!',
    'rip_church_gui_policy_help':
        'Church policy · Ecumenism is locked until every requirement in its tooltip is met.',
    'rip_church_gui_policy_help_tt':
        'Local Synod opens the institution choices.\\n'+ECUMENISM_TT,
    'rip_church_gui_parish_list_title': 'COMMUNITY RIGHTS',
    'rip_church_gui_parish_list_title_tt': COMMUNITIES_TT,
    'rip_church_gui_parish_empty_state': '[Root.GetChurchParishRegisterState]',
    'rip_church_gui_parish_empty_state_tt':
        'Community rights are guaranteed and revoked from the selected province panel. The summary above updates monthly.',
    'rip_church_gui_parish_register_empty':
        '§HNo community rights are guaranteed.§!\\n\\nThis register tracks provincial charters of protection rather than exact canonical status or voluntary assent to the Union. A guarantee protects community rights without converting the province or bringing it into the Union.\\n\\nProvince · Faith · Status',
    'rip_church_gui_parish_register_active':
        '§HOrthodox communities§!\\nProvince · Faith · Rights\\n\\n§HCatholic communities§!\\nProvince · Faith · Rights\\n\\nSelect an owned province with guaranteed rights to inspect or revoke its guarantee.',
    'rip_church_gui_parish_register_active_tt':
        'Provincial charters of protection, distinct from exact canonical parish status or voluntary assent to the Union.\\n\\n§HOrthodox communities§!\\nProvince · Faith · Rights\\n\\n§HCatholic communities§!\\nProvince · Faith · Rights\\n\\nSelect an owned province with guaranteed rights to inspect or revoke its guarantee.',
    'rip_church_gui_recognize_parish': 'Guarantee community rights',
    'rip_church_gui_recognize_parish_tt':
        'Select an owned Orthodox, Muscovite Orthodox or Catholic province, then use Guarantee community rights in its province panel.\\n\\n'+RITE_TERMS,
    'rip_church_gui_recognize_help': 'Requires an eligible owned province to be selected.',
    'rip_church_gui_recognize_help_tt': 'Community rights are guaranteed from the selected province panel.',
    'rip_church_gc_curia_heading': 'CURIA RELATIONS',
    'rip_church_gc_contact_title': 'PAPAL CONTACT',
    'rip_church_gc_contact_title_tt': 'A limited diplomatic audience with the Holy See.',
    'rip_church_gc_deputation_button': 'Send diplomatic mission — 50¤',
    'rip_church_gc_holy_see_gift_button': 'Send a gift to Rome',
    'rip_church_gc_holy_see_gift_button_tt':
        'Send 100 ducats to the Holy See. The Papal State gains +25 opinion of us, decaying by 5 per year. Available once every five years. Requires the Catholic Papal State, peace and 100 ducats. This is diplomatic goodwill only: no Patriarch Authority, Curia vote, cardinal or electoral influence is gained.',
    'rip_church_gc_holy_see_gift_summary':
        'Gift: §Y100 ducats§! · §G+25 Papal opinion§! · every 5 years',
    'rip_church_gc_icons_title': 'DEVOTIONAL ICON',
    'rip_church_gc_icon_liturgy_state': 'Liturgy\\n§G+1 yearly prestige; +1 diplomatic reputation; +20% improve relations§!',
    'rip_church_gc_icon_learning_state': 'Learning\\n§G-5% development cost; -5% technology cost§!',
    'rip_church_gc_icon_charity_state': 'Almsgiving\\n§G-1 national unrest; -10% stability cost§!',
 'rip_church_gc_native_privileges_button': 'Manage',
 'rip_church_gc_native_privileges_button_tt': 'Open church privileges. Opening this menu is free; only choosing a privilege spends resources.',
 'rip_church_ro_heading': 'The Muscovite Church',
 'rip_church_ro_policies_title': 'Church policies',
 'rip_church_icon_war_button': 'Frontier Intercession',
 'rip_church_icon_mercy_button': 'Mercy of the East',
 'rip_church_icon_building_button': 'Cathedral Stewardship',
 'rip_church_icon_mission_button': 'Muscovite Mission',
 'rip_church_ro_status': '[Root.GetChurchROStatus] · RD [Root.GetChurchROReformDesire]%',
 'rip_church_break_communion_title': 'Renounce the patriarchal settlement',
 'rip_church_break_communion_desc': 'Renounce recognized communion with the Eastern sees and proclaim an independent universal church. Such a breach deepens confessional distrust abroad and cancels earlier reconciliation settlements.',
 'rip_church_oppose_union_title': 'Change our policy toward the Union',
 'rip_church_oppose_union_desc': 'Adopt or lift state opposition to the Union of the Churches, stiffening local parish resistance against unionist conversion.',
 'rip_church_withdraw_union_support_title': 'Withdraw royal support for the Union',
 'rip_church_withdraw_union_support_desc': 'End the Catholic crown\'s patronage. Any Centre of Union under our rule loses its eligible patron and ceases to operate. Earlier foundation and negotiation payments are not refunded.',
 'rip_church_opinion_union_opposition': 'State opposition to the Union',
 'rip_church_center_active': 'Our Centre of Union is active',
 'rip_church_center_suspended': 'Our Centre is suspended by occupation',
 'rip_church_center_elsewhere': 'The single Centre is held by another country',
 'rip_church_center_absent': '§RNo Centre of Union is established§!',
 'rip_church_icon_no_fuel': 'Blocked: at least 10 Fervor is required.',
 'rip_church_icon_no_slot': 'Blocked: authority currently provides no vacant icon slot.',
 'rip_church_icon_cooldown': 'Blocked: one year must pass after the previous activation of this icon.',
 'rip_church_icon_can_activate': 'Ready to activate.',
 'rip_church_icon_can_deactivate': 'Active: click to deactivate without a refund.',
 'rip_church_ro_high': 'Centralized church administration',
 'rip_church_ro_max': 'Intensive church centralization',
 'rip_church_ro_high_recognized': 'Recognized central administration',
 'rip_church_ro_max_recognized': 'Recognized intensive centralization',
 'rip_church_ro_schism': 'Universal claims in schism',
 'rip_church_reconciliation_unrest': 'Opposition to reconciliation',
 'rip_church_gc_infrastructure': 'Eastern church foundations',
 'rip_church_gc_coexistence': 'Agreement on coexistence',
 'rip_church_gc_legate': 'Papal legate',
 'rip_church_gc_dynastic': 'Papal support for legitimacy',
 'rip_church_gc_prestige': 'Papal recognition of standing',
 'rip_church_rite': 'Guaranteed community rights',
 'rip_church_rite_favoured': 'Protected local tradition',
 'rip_church_rite_ecumenical': 'Ecumenical accommodation',
 'rip_church_rite_revoked': 'Revoked community rights',
 'rip_church_gc_roman_resistance': 'Resistance to Roman integration',
 'rip_church_conversion_resistance': 'Resistance to jurisdictional pressure',
 'rip_church_gc_local_see': 'Local Eastern Catholic see',
 'rip_church_conversion_pressure': 'Recent missionary pressure',
 'rip_church_opinion_ro_recognized': 'Recognized Orthodox communion',
 'rip_church_opinion_ro_unrecognized': 'Shared faith, disputed jurisdiction',
 'rip_church_opinion_ro_schism': 'Rival universal claims',
 'rip_church_opinion_gc_catholic_east': 'Communion with Eastern autonomy',
 'rip_church_opinion_gc_catholic_middle': 'Balanced communion with Rome',
 'rip_church_opinion_gc_catholic_rome': 'Close Roman communion',
 'rip_church_opinion_gc_orthodox_east': 'Respect for Eastern tradition',
 'rip_church_opinion_gc_orthodox_middle': 'Balanced confessional relations',
 'rip_church_opinion_gc_orthodox_rome': 'Rivalry over Roman integration',
 'rip_church_opinion_gc_ecumenical': 'Ecumenical settlement',
 'rip_church_opinion_gc_ro_schism': 'Conflicting ecclesiastical claims',
 'rip_church_opinion_propagation_conflict': 'Missionary intervention in our parishes',
})
DATA.update({
 'rip_church_ro_window_toggle': 'Policies',
 'rip_church_ro_window_toggle_tt': 'Show or hide the Muscovite Church policy window. Click a policy icon there to activate or deactivate it; the lower icon tray stays idle.',
 'rip_church_ro_action_fuel': '§RNeeds 10 Fervor§!',
 'rip_church_ro_action_slot': '§RNo free policy slot§!',
 'rip_church_ro_action_cooldown': '§RCooldown: one year§!',
 'rip_church_policy_mission_tt': '§YApostolic Mission§! is active in the church panel',
 'rip_church_policy_dlc_tt': '§YCradle of Civilization§! is enabled',
 'rip_church_policy_merchant_tt': 'A §Ymerchant§! is present in this node',
 'rip_church_policy_share_tt': 'At least §Y50% trade power§! in this node',
 'rip_church_policy_parish_tt': 'In this node: an §Yowned, controlled core of your state faith§! with a §Ytemple or cathedral§!, connected to the capital through controlled cores of your state faith',
 'rip_church_policy_target_tt': 'In this node: an §Yeligible settled province§! beside a capital-connected Muscovite parish',
})
# ---- Muscovite Church window: the Fervor cycle, the four policies, the mission-node steps.
# One rule, tested in tests/check_ro_fervor_cycle.py; every number below repeats it:
#   income = authority band 2 / 3 / 4 / 5 + 3 for every funded node
#   upkeep = 3 for every active policy; a policy costs 10 to start, a node 10 to found
#   authority also sets the slots: 1 / 2 / 3 / 4
RO_PAY='Costs §Y10 Fervor§! to start and §R3 Fervor§! a month to keep.'
RO_REUSE=' Reactivation only after a year. Closing it refunds nothing.'
for key,name,detail,(benefit,benefit_second) in (
 ('war','Frontier Intercession',
  'Steppe border: your settled provinces bordering another steppe power, gain §G+20% defensiveness§! and §G+1 attrition§! for invaders.\\nAt war with a steppe power: §G+5% discipline§! and §G+10% manpower recovery§!, applied within a month of the war.',
  ('§G+20%§!','§G+5%§!')),
 ('mercy','Mercy of the East',
  'The eastern lands, the Volga, the Urals and Siberia: §G-10% local autonomy§! and §G-1 local unrest§! in your provinces there, whatever their faith.',
  ('§G-10%§!','§G-1§!')),
 ('building','Cathedral Stewardship',
  'Parishes with a completed cathedral: §G-25% construction cost§! there, for every building and not only churches. A temple or cathedral is what a mission node needs.',
  ('§G-25%§!','§GAll building types§!')),
 ('mission','Muscovite Mission',
  'Settled provinces of another faith, Orthodox ones excluded: §G+2% local missionary strength§!. It opens the funding of mission nodes, which pay Fervor. Closing it closes every node. It needs §Y20 Fervor§! in the pool: 10 to start it and 10 to found the first node.',
  ('§G+2%§!',''))):
 DATA['rip_church_icon_'+key]=DATA['rip_church_icon_'+key+'_button']
 DATA['rip_church_icon_'+key+'_label']='[Root.GetChurchIcon'+key.title()+'Name]'
 DATA['rip_church_icon_'+key+'_benefit']=benefit
 DATA['rip_church_icon_'+key+'_benefit_second']=benefit_second
 DATA['rip_church_icon_'+key+'_action']='[Root.GetChurchIcon'+key.title()+'Action]'
 DATA['rip_church_icon_'+key+'_button_tt']='§Y'+name+'§!\\n'+detail+'\\n'+RO_PAY+RO_REUSE+'\\n[Root.GetChurchIcon'+key.title()+'Access]'
 DATA['desc_rip_church_icon_'+key]='§Y'+name+'§!\\n'+detail+'\\n'+RO_PAY
 for suffix in ('action','benefit','benefit_second'):
  DATA['rip_church_icon_'+key+'_'+suffix+'_tt']=DATA['rip_church_icon_'+key+'_button_tt']
for key in ('heading','status'):
 DATA['rip_church_ro_'+key+'_tt']=DATA['rip_church_ro_'+key]
DATA['rip_church_ro_status_tt']='[Root.GetChurchROStatus]\\nReform desire: [Root.GetChurchROReformDesire]%. Autocephaly, the patriarchate, the book reform, the councils and the later synodal settlement raise it. A deliberate break with the Eastern churches is irreversible only above 100%; reform desire never creates a schism by itself.\\n1448 establishes an Orthodox metropolitanate. 1589-1593 recognition preserves Orthodoxy. The Raskol after 1666 is an internal ritual conflict: the state and provinces keep their religion. A ritual compromise prevents its disaster. A separate Muscovite confession requires a deliberate break with the other Eastern churches.'
DATA['rip_church_icon_toggle_label']='Switch on / off'
DATA.update({
 # The land modifiers the policies and funded nodes lay; names and descriptions as the player meets them.
 'rip_church_icon_war_steppe': 'Intercession against the steppe',
 'desc_rip_church_icon_war_steppe': 'The church blesses a war against a steppe power: discipline and manpower recovery rise while it lasts.',
 'rip_church_frontier_watch': 'Church frontier watch',
 'desc_rip_church_frontier_watch': 'Monasteries and parish bells warn and shelter the steppe border: defensiveness, and attrition for invaders.',
 'rip_church_eastern_clemency': 'Clemency in the east',
 'desc_rip_church_eastern_clemency': 'The church pleads for the peoples of the east: less unrest and a firmer hold on the province.',
 'rip_church_cathedral_drive': 'Church building drive',
 'desc_rip_church_cathedral_drive': 'An established cathedral keeps masons and workshops busy: construction costs are reduced for all buildings here while the policy is active.',
 'rip_church_preaching': 'Preaching to other faiths',
 'desc_rip_church_preaching': 'The Mission policy strengthens the missionaries working in this province.',
 'rip_church_node_courtyards': 'Monastic trade courtyards',
 'desc_rip_church_node_courtyards': 'Monasteries trade in this trade node: more trade power here and more preachers, while the node is funded.',
 # The three tiles. Every number is a literal defined_text ladder (see the readouts below).
 'rip_church_ro_policies_title': 'Church policies',
 'rip_church_ro_policies_title_tt': 'Click a policy to switch it on or off. '+RO_PAY+' Each acts only where it was made for: the steppe frontier, the eastern lands, parishes with a cathedral, provinces of other faiths. Hover a policy for its effects.',
 'rip_church_ro_fervor_label': 'Fervor',
 'rip_church_ro_fervor_value': '[Root.GetChurchROFervor] / 100',
 'rip_church_ro_fervor_sub': 'Net [Root.GetChurchRONet] / month',
 'rip_church_ro_nodes_label': 'Nodes',
 'rip_church_ro_nodes_value': '[Root.GetChurchRONodes] / [Root.GetChurchRONodeLimit]',
 'rip_church_ro_nodes_sub': '[Root.GetChurchRONodeIncome] Fervor / mo',
 'rip_church_ro_policies_label': 'Policies',
 'rip_church_ro_policies_value': '[Root.GetChurchROPolicies] / [Root.GetChurchROCapacity]',
 'rip_church_ro_policies_sub': '[Root.GetChurchROUpkeep] Fervor / mo',
 # The three numbered steps of the mission network and the button of the second.
 'rip_church_ro_steps_title_tt': 'Three steps start the Muscovite mission network.\\n§Y1.§! Switch on the Mission policy above.\\n§Y2.§! Fund a trade node here: §Y10 Fervor§! once, then §G+3 Fervor§! a month and trade power in your parishes there.\\n§Y3.§! In the Trade window of that node choose the Missionary Network policy, which converts neighbouring provinces gradually.\\nFunding alone converts nothing. The first node offsets Mission upkeep: +3 - 3 = 0, and authority supplies the remaining income.',
 'rip_church_ro_step1': '[Root.GetChurchROStep1]',
 'rip_church_ro_step1_tt': 'Mission is the fourth policy above. It must stay on: closing it closes every funded node.\\n[Root.GetChurchIconMissionAccess]',
 'rip_church_ro_step2': '[Root.GetChurchROStep2]',
 'rip_church_ro_step2_tt': '[Root.GetChurchRONodeHint]\\nA node costs §Y10 Fervor§! once, then pays §G+3 Fervor§! a month. It needs a merchant, 50% trade power, a connected parish with a temple or cathedral and a province to convert. One node is allowed; two at 65% Patriarch Authority, regardless of communion. Below 65%, monthly maintenance closes excess nodes. The first node pays for Mission: +3 income minus 3 upkeep, leaving authority income.',
 'rip_church_ro_step3': '[Root.GetChurchROStep3]',
 'rip_church_ro_step3_tt': 'Open the funded node in the Trade window and select the Missionary Network trade policy. It costs no ducats and converts settled provinces beside your parishes, slowly. Independent Orthodox states stay protected until communion is renounced.',
 'rip_church_nodes_button': 'Choose trade node',
 'rip_church_nodes_button_tt': '[Root.GetChurchRONodeHint]\\nOpens the trade nodes that qualify now and those already funded, each with its price and return. Opening the list costs nothing.',
 'rip_church_ro_action_active': '§GOn: click to close, no refund§!',
 'rip_church_ro_action_fuel_mission': '§RNeeds 20 Fervor§!',
 'rip_church_icon_no_fuel_mission': 'Blocked: the Mission policy needs 20 Fervor in the pool, 10 to start it and 10 to found its first node.',
 'rip_church_ro_action_ready': '§Y10 now, then 3 a month§!',
 'rip_church_mission_network_desc': '§YMuscovite missionary network§!\\n§Y1. Fund:§! Religion -> Policies -> Choose trade node. A node costs §Y10 Fervor§! once, then pays §G+3 Fervor§! a month. Limit: §Y1 node§! (§Y2§! at 65% Patriarch Authority, regardless of communion).\\n§Y2. Select:§! Choose this trade policy in the funded node. The requirements below must stay fulfilled.\\n§YTargets:§! Neighbouring settled provinces along your capital-connected core parishes. Protected rites, active missionaries, religious centres, religious zeal and Rome are excluded. Independent Orthodox states are protected until you renounce communion. Conversion is gradual.',
 'rip_church_policy_mission_tt': 'The §YMission§! policy is on in the church window',
 'rip_church_policy_funded_tt': '§YThis trade node§! is funded: Religion -> Policies -> Choose trade node',
 # The menu of nodes: one window, a line for every node that can be funded or closed now.
 'rip_church_nodes.1.t': 'Fund mission nodes',
 'rip_church_nodes.1.d': '§YFervor§! [Root.GetChurchROFervor] / 100, net [Root.GetChurchRONet] a month. Funded nodes: [Root.GetChurchRONodes] / [Root.GetChurchRONodeLimit].\\n\\nA funded node plants monastic trade courtyards in a trade node. It costs §Y10 Fervor§! once, then pays §G+3 Fervor§! a month, and every parish of yours there that has a temple or cathedral gains §G+20% trade power§! and §G+1% missionary strength§!. Afterwards choose the Missionary Network trade policy in that node, in the Trade window, to convert neighbouring provinces gradually.\\n\\nOnly nodes that qualify are listed: a merchant, 50% trade power, a connected parish with a temple or cathedral, and a province to convert. A funded node can be closed here, though its 10 Fervor are not refunded.',
})
RO_TILE_TT={
 'fervor':'§WFervor§!\\nThe currency of the church, at most §Y100§!. It is spent to start policies and to found nodes, §Y10§! each, and paid in by authority and by funded nodes.\\nThis month: authority [Root.GetChurchROBase], nodes [Root.GetChurchRONodeIncome], policies [Root.GetChurchROUpkeep], net [Root.GetChurchRONet].\\nIf the pool cannot pay the upkeep, the newest policy closes first.',
 'nodes':'§WMission nodes§!\\nA funded node plants monastic trade courtyards in a trade node: §G+3 Fervor§! a month, and in your parishes there that have a temple or cathedral §G+20% trade power§! and §G+1% missionary strength§!.\\nIt costs §Y10 Fervor§! once. One node is allowed; two at 65% Patriarch Authority, regardless of communion. Below 65%, monthly maintenance closes excess nodes. The first node pays for Mission: +3 income minus 3 upkeep, leaving authority income. It needs the Mission policy.',
 'policies':'§WActive policies§!\\nPatriarch Authority sets how many may be on at once: §Y1§! below 30%, §Y2§! from 30%, §Y3§! from 65%, §Y4§! from 90%. Each costs §R3 Fervor§! a month, so income decides how many you can keep: below 30% authority, one policy without a node drains 1 Fervor/month. The first node offsets Mission upkeep; at 65% authority two nodes can sustain three policies. All four always drain the pool.',
}
for tile,tip in RO_TILE_TT.items():
 for part in ('label','value','sub'): DATA[f'rip_church_ro_{tile}_{part}_tt']=tip
DATA.update({
 'rip_church_gc_heading': 'Union of the Churches',
 'rip_church_gc_orientation': '[Root.GetChurchGCOrientation]',
 'rip_church_gc_resources': 'Communion balance: [Root.GetChurchBalanceValue]\\nPapal Standing: §Y[Root.rip_church_papal_standing.GetValue] / 100§!\\nMonthly rate: [Root.GetChurchStandingRate]',
 'rip_church_gc_balance_negative': '§R[Root.rip_church_communion.GetValue]§!',
 'rip_church_gc_balance_positive': '§Y[Root.rip_church_communion.GetValue]§!',
 'rip_church_gc_center_state': '[Root.GetChurchCenterStatus]',
 'rip_church_gc_policy_label': 'Communion policy',
 'rip_church_gc_policy_cost': '§Y25§!   |   §Y20§! balance',
 'rip_church_gc_privilege_state': 'Active privilege\\n§H[Root.GetChurchPrivilege]§!',
 'rip_church_gc_help': 'Start with Privileges. Community rights: select an owned province.\\nHover buttons for costs and conditions.',
 'rip_church_privileges_button': 'Privileges',
 'rip_church_center_button': 'Union seat',
 'rip_church_ecumenism_button': 'Ecumenism',
 'rip_church_standing_rate_zero': '§Y+0.00§!',
 'rip_church_standing_rate_east': '§G+0.10§!',
 'rip_church_standing_rate_middle': '§G+0.25§!',
 'rip_church_standing_rate_rome': '§G+0.50§!',
})
DATA.update({
 'rip_church_privileges_button': 'Synod',
 'rip_church_privileges_button_tt': 'Convene the local Greek Catholic synod. Choose Eastern foundations or a compact of coexistence, which needs guaranteed community rights in at least one province. These use Patriarch Authority and ducats, and occupy a separate local ten-year slot. One Curia petition may run at the same time. Opening the menu is free.\\nCurrent institution: [Root.GetChurchLocalInstitution]',
 'rip_church_gc_native_privileges_button': 'Synod',
 'rip_church_gc_native_privileges_button_tt': 'Choose an institution of the Greek Catholic hierarchy. The picture shows the active local institution; these are not Orthodox icon bonuses. Opening the synod is free.\\nCurrent institution: [Root.GetChurchLocalInstitution]',
 'rip_church.6.t': 'The Local Synod',
 'rip_church.6.d': 'Our Eastern hierarchy can organize church infrastructure or agree protections for the rites of its parishes. These local institutions spend Patriarch Authority and ducats and share a separate ten-year synod slot. One bounded Curia petition may operate at the same time; only one Curia petition can be active.\\n\\nCurrent local institution: [Root.GetChurchLocalInstitution]\\nPapal petitions are available in the Curia tab of the church panel.',
 'rip_church_gc_curia_heading': 'The Holy See and the Union',
 'rip_church_gc_curia_status': '[Root.GetChurchCuriaStatus]',
 'rip_church_gc_curia_good': 'In communion with Rome',
 'rip_church_gc_curia_cold': 'Roman support requires better relations',
 'rip_church_gc_curia_war': 'At war with the Papal State',
 'rip_church_gc_curia_absent': 'The Catholic Papal State is absent',
 'rip_church_gc_rome_resources': 'Papal opinion: [Root.GetChurchPapalOpinion]\\nStanding: §Y[Root.rip_church_papal_standing.GetValue] / 100§!\\nMonthly growth: [Root.GetChurchCuriaRate]',
 'rip_church_gc_opinion_value': '§Y[Root.rip_church_papal_opinion.GetValue]§!',
 'rip_church_gc_opinion_negative': '§R[Root.rip_church_papal_opinion.GetValue]§!',
 'rip_church_gc_opinion_absent': 'Unavailable',
 'rip_church_gc_rate_paused': 'Paused',
 'rip_church_gc_controller_label': 'Controller',
 'rip_church_gc_controller_name': '[rip_church_gc_controller.GetName]',
 'rip_church_gc_controller_none': 'No current controller',
 'rip_church_gc_pope_shield_tt': 'The Catholic Papal State. Click to open its country view. Opinion of us: [Root.GetChurchPapalOpinion]. The displayed opinion refreshes monthly and when opening the Curia tab; petition conditions always use current relations.',
 'rip_church_gc_controller_shield_tt': 'Curia controller for the current pontificate: [Root.GetChurchCuriaController]. This country won the last election; this is not a prediction of the next election. Click to open its country view.',
 'rip_church_gc_petitions_title': 'Papal petitions',
 'rip_church_gc_curia_privilege': 'Active church privilege\\n§H[Root.GetChurchPrivilege]§!',
 'rip_church_gc_donate_label': 'Donate',
 'rip_church_gc_donate_button_tt': 'Donate 100 ducats: gain 10 Papal Standing and +25 Papal opinion, decaying by 5 per year. Once every five years, including after a change of religion. Requires the Catholic Papal State, peace with it and at most 90 Standing. With Emperor, 50 ducats reach the Curia Treasury and 50 the Papal State; otherwise all 100 go to the Papal State. This grants no vote or invested papal influence.',
 'rip_church_gc_donation_cost': 'Donation to the Holy See\\n§Y100 ducats§!\\n§G+10 Standing§!; §G+25 Papal opinion§!',
 'rip_church_gc_donation_state': '[Root.GetChurchDonationState]',
 'rip_church_gc_donation_ready': 'Donation available',
 'rip_church_gc_donation_wait': 'Wait five years after the last donation',
 'rip_church_gc_donation_blocked': 'Donation requirements are not met',
 'rip_church_gc_donation_opinion': 'Donation from an Eastern Catholic church',
 'rip_church_opinion_gc_deputation': 'Audience by an Eastern Catholic deputation',
 'rip_church_opinion_gc_donation': 'Donation from an Eastern Catholic church',
 'rip_church_gc_local_reserved': 'A local synod institution is already active',
 'rip_church_gc_church_tax': 'Papal licence for church revenues',
 'desc_rip_church_gc_church_tax': 'A ten-year curial privilege: +10% national tax and -5% building cost.',
 'rip_church_gc_blessing': 'Papal blessing of the Union',
 'desc_rip_church_gc_blessing': 'A ten-year curial privilege: +1 yearly prestige and +5% army morale.',
 'rip_church_gc_usury': 'Curial settlement of debts',
 'desc_rip_church_gc_usury': 'A ten-year curial privilege: -0.25 interest, +0.05 yearly inflation reduction and -0.02 yearly corruption.',
 'rip_church_gc_holy_war': 'Papal support for the war effort',
 'desc_rip_church_gc_holy_war': 'A ten-year curial privilege: +7.5% manpower recovery and -2.5% land maintenance.',
 'rip_church_gc_saint': 'Recognition of a local saint',
 'desc_rip_church_gc_saint': 'The petition granted +1 stability immediately. It reserves the Curia petition slot for ten years and gives no additional ongoing bonus.',
 'rip_church_gc_monopoly': 'Papal commercial charter',
 'desc_rip_church_gc_monopoly': 'The petition granted +1 mercantilism immediately. It reserves the Curia petition slot for ten years and gives no additional ongoing bonus.',
})
for page in ('union','curia'):
 for tab in ('union','curia'):
  key=f'rip_church_gc_{tab}_tab_{page}'
  DATA[key]=tab.title()
for key in list(DATA):
    match=re.fullmatch(r'rip_church_(ro|gc)(?:_(east|middle|rome))?_pa_(country|local)_(\d+)',key)
    if match:
        DATA[key]='Church authority adjustment: '+str(int(match[4])*5)+'%'
        DATA['desc_'+key]='The strength of the local hierarchy determines its influence here. Its effects change for every five points of Hierarchical Capacity.'

DATA.update({
 'rip_church_gc_course_range':'East -100     |     Balanced -40 ... +40     |     Rome +100',
 'rip_church_gc_course_range_tt':'The current orientation controls access to local and Roman privileges. Monthly Standing is +0.10 / +0.25 / +0.50 only while a Catholic Papal State exists, is at peace with us and has at least +50 opinion of us.',
 'rip_church_gc_privilege_state':'[Root.GetChurchSlotState]\\n§H[Root.GetChurchPrivilege]§!',
 'rip_church_gc_curia_privilege':'[Root.GetChurchSlotState]\\n§H[Root.GetChurchPrivilege]§!',
 'rip_church_gui_parishes_heading':'Community rights',
 'rip_church_gui_coexistence':'[Root.GetChurchCoexistenceState]',
 'rip_church_gui_coexistence_active':'§GCompact of coexistence active§!',
 'rip_church_gui_coexistence_ecumenical':'§GEcumenical settlement concluded§!',
 'rip_church_gui_coexistence_local':'Community rights stay guaranteed province by province',
 'rip_church_gui_parish_counts':'Eastern communities: §Y[Root.rip_church_gui_eastern_parishes.GetValue]§!\\nLatin communities: §Y[Root.rip_church_gui_latin_parishes.GetValue]§!',
 'rip_church_gui_parish_counts_tt':'Counts only our provinces; refreshed on opening this tab and monthly. Tracks provincial charters of protection rather than exact canonical parish status or voluntary assent to the Union. Guaranteeing community rights preserves the province religion; it is not converted and does not enter the Union. Select an owned province to guarantee or revoke its rights.',
 'rip_church_gui_network_title':'One shared Centre of Union',
 'rip_church_gui_network_scope':'[Root.GetChurchNetworkScope]',
 'rip_church_gui_network_normal':'Network access: §Yrings 0-2§!\\nLatin consent: §Yring 0 only§!',
 'rip_church_gui_network_extended':'Network access: §Yrings 0-4§!\\nLatin consent: §Yextended network§!',
 'rip_church_gui_network_none':'No active network\\nEstablish or restore the shared Union seat',
 'rip_church_gui_network_scope_tt':'Rings are connected areas, bridged by existing Greek Catholic parishes. The native centre also checks its 150 distance limit. Nearby Eastern targets have higher weights; Latin targets need explicit consent and have lower base priority. Recognized rites are excluded. Occupation suspends the centre while retaining the one world slot.',
 'rip_church_gui_found_center':'Establish Union seat',
 'rip_church_gui_found_center_tt':'Pay §Y100 ADM and one year of income§! to establish the sole Centre of Union. Requires peace, stability +1, an eligible controlled Greek Catholic core with development 10 and a temple or cathedral. An occupied centre still reserves the world slot. Founding cooldown: twenty years.',
 'rip_church_gui_slot_state':'[Root.GetChurchSlotState]',
 'rip_church_gui_slot_free':'Shared privilege: §G0 / 1§!',
 'rip_church_gui_slot_used':'Shared privilege: §Y1 / 1§!',
 'rip_church_gui_slot_patron':'Catholic patron: local GC slot unavailable',
 'rip_church_gui_slot_state_tt':'Eastern foundations and coexistence share one ten-year local synod slot. One Curia petition may operate at the same time, but Curia petitions share their own ten-year slot. A saint or trade charter gives an immediate reward but reserves the Curia slot. Opening menus never pays for an institution or petition.',
 'rip_church_gui_active_institution':'Active institution\\n§H[Root.GetChurchPrivilege]§!',
 'rip_church_gui_synod':'Local synod',
 'rip_church_gui_ecumenism':'Ecumenism',
 'rip_church_gui_paths_heading':'Paths to the Union',
 'rip_church_gui_path_status':'[Root.GetChurchUnionPathState]',
 'rip_church_gui_path_orthodox':'Orthodox acceptance of the Union',
 'rip_church_gui_path_catholic':'Catholic patronage of Eastern provinces',
 'rip_church_gui_path_patron':'§GCatholic patron of the Union§!',
 'rip_church_gui_path_identity':'[Root.GetChurchUnionPathIdentity]',
 'rip_church_gui_identity_orthodox':'State acceptance changes our confession.\\nExisting communities need separate guarantees of their rights.',
 'rip_church_gui_identity_catholic':'Patronage preserves our Catholic confession.\\nThe state action changes one Eastern province\'s faith to Greek Catholic.',
 'rip_church_gui_paths_title':'Negotiations and settlement',
 'rip_church_gui_florence':'Florentine precedent',
 'rip_church_gui_florence_tt':'Invoke an early union drawing on the Florentine precedent of 1439, distinct from the Brest synod of 1596. Begin in 1444-1501: §Y200 ADM, 100 DIP and one year of income§!. Requires peace, stability +2, Papal opinion +100 and an eligible Orthodox core province. After five years, peace, stability and relations are checked again. Orthodox acceptance changes the state faith; Catholic completion grants patronage and draws one eligible province into the Union. One attempt.',
 'rip_church_gui_adopt':'Accept the Union',
 'rip_church_gui_adopt_tt':'Conclude the later Orthodox path of union from 1596, paying §Y100 ADM and 100 DIP§!. Requires a Ruthenian realm, peace, stability, Catholic ties or union pressure, and qualifying Orthodox provinces. Catholic states cannot pursue this settlement.',
 'rip_church_gui_sponsor':'Sponsor the Union',
 'rip_church_gui_sponsor_tt':'From 1596, pay §Y100 ADM, 100 DIP and one year of income§! to support the Union while remaining Catholic. Requires peace, stability +1, peace with the Papal State, and a qualifying Orthodox core province. This royal act brings one eligible province into the Union; it is separate from a charter of community rights and does not establish local consent.',
 'rip_church_gui_path_progress':'[Root.GetChurchFlorenceProgress]',
 'rip_church_gui_florence_wait':'Florentine precedent: five-year negotiations',
 'rip_church_gui_florence_due':'Term complete: settlement conditions must hold',
 'rip_church_gui_florence_done':'§GFlorentine precedent carried forward§!',
 'rip_church_gui_florence_none':'No Florentine-precedent negotiations in progress',
 'rip_church_gui_patron_network':'Parishes and Union seat',
 'rip_church_gui_patron_network_tt':'Open the parish and centre panel. Catholic patrons can establish the centre and grant Latin consent; the Greek Catholic synod and petitions require that state confession.',
 'rip_church_gui_province_network':'Rite: [Root.GetChurchRiteFamily]\\nNetwork: [Root.GetChurchProvinceRing]\\n[Root.GetChurchProvinceUnionAccess]',
 'rip_church_gui_rite_eastern':'Orthodox', 'rip_church_gui_rite_latin':'Catholic',
 'rip_church_gui_ring_outside':'outside the connected rings',
 'rip_church_gui_protected':'§GCommunity rights guaranteed: spared Union backlash§!',
 'rip_church_gui_access_yes':'Network permits conversion; native range applies',
 'rip_church_gui_access_no':'§YUnion conversion conditions are not met§!',
 'rip_church_gui_province_network_tt':'Recognition keeps the local confession. Latin consent permits gradual conversion and is not recognition. Connected rings trace the Union seat\'s reach across neighbouring parishes rather than diocesan borders. Native distance and conversion rules still apply. Refreshes with monthly network maintenance.',
})
DATA['rip_church_center_button_tt']='§YCentre and parishes§!\\nOpen the network panel, review recognized rites and Latin consent, or establish the sole Centre of Union.'
DATA['rip_church_gui_synod_tt']=DATA['rip_church_privileges_button_tt']
DATA['rip_church_gui_ecumenism_tt']=ECUMENISM_TT
for i in range(5): DATA['rip_church_gui_ring_'+str(i)]='ring '+str(i)
# The button is named rip_church_gc_{tab}_tab_{page}, so its label and tooltip depend on the tab alone
# (tests/check_gc_curia_window.py pins that naming). The third tab lists communities whose rights are guaranteed.
TAB_LABEL={'union':'Union','curia':'Curia','parishes':'Communities'}
TAB_TT={
 'union':'The Union of the Churches: status, local synod, ecumenism and devotional icons. Orthodox and Catholic states see their historical paths to the Union here.',
 'curia':'Rome as a diplomatic contact; no numerical standing or electoral rights.',
 'parishes':COMMUNITIES_TT}
for page in ('union','curia','parishes'):
 for tab in ('union','curia','parishes'):
  key=f'rip_church_gc_{tab}_tab_{page}'
  DATA[key]=TAB_LABEL[tab]
  DATA[key+'_tt']=TAB_TT[tab]
for key in list(DATA):
 if key.startswith('rip_church_gui_') and not key.endswith('_tt'): DATA.setdefault(key+'_tt',DATA[key])
for key in ('rip_church_gc_privilege_state_tt','rip_church_gc_curia_privilege_tt'): DATA[key]=DATA['rip_church_gui_slot_state_tt']

DATA.update({
 'rip_church.6.d':'The Eastern hierarchy may organize church infrastructure or conclude a compact of coexistence, which needs community rights guaranteed in at least one province. Both are local synodal institutions, spend Patriarch Authority and ducats, and share one ten-year synod slot.',
 'rip_church_gc_heading':'THE UNION OF THE CHURCHES',
 'rip_church_gc_resources':'Eastern hierarchy in communion with Rome\\nCommunity rights are guaranteed province by province',
 'rip_church_gc_resources_tt':'The main religion window shows Patriarch Authority. Guaranteed community rights are tracked separately for each province.',
 'rip_church_gui_parishes_title':'Community rights',
 'rip_church_gui_parish_counts':'Eastern communities: §Y[Root.rip_church_gui_eastern_parishes.GetValue]§!\\nLatin communities: §Y[Root.rip_church_gui_latin_parishes.GetValue]§!',
 'rip_church_gui_parish_counts_tt':'Counts only our provinces and refreshes monthly. Tracks provincial charters of protection rather than exact canonical parish status or voluntary assent to the Union. Guaranteeing community rights preserves the province religion; it is not converted and does not enter the Union. Select an owned province to guarantee or revoke its rights.',
 'rip_church_gui_institutions_title':'Local synodal institutions',
 'rip_church_gui_slot_state':'[Root.GetChurchSlotState]',
 'rip_church_gui_slot_free':'Synodal institution: §G0 / 1§!',
 'rip_church_gui_slot_used':'Synodal institution: §Y1 / 1§!',
 'rip_church_gui_slot_state_tt':'Infrastructure and coexistence share one ten-year local synod slot. One Curia petition can coexist, with its own one-at-a-time ten-year slot. Opening the synod is free.',
 'rip_church_gui_active_institution':'Active institution\\n§H[Root.GetChurchPrivilege]§!',
 'rip_church_gui_synod':'Local synod',
 'rip_church_gui_synod_tt':'Choose Eastern foundations, or a compact of coexistence once community rights are guaranteed in at least one province. These use Patriarch Authority and ducats and last ten years.',
 'rip_church_gui_ecumenism':'Ecumenism',
 'rip_church_gui_ecumenism_tt':ECUMENISM_TT,
 'rip_church_gui_local_note':'No automatic centre converts neighbouring provinces.',
 'rip_church_gui_patron_state':'[Root.GetChurchPatronState]',
 'rip_church_gui_patron_active':'§GCatholic patronage is established§!\\nThe state remains Catholic; parish changes require explicit events or decisions.',
 'rip_church_gui_patron_inactive':'Patronage has not been established',
 'rip_church_gui_sponsor_tt':'From 1596, pay §Y100 ADM, 100 DIP and one year of income§! to support the Union while remaining Catholic. Requires peace, stability +1, peace with the Papal State, and a qualifying Orthodox core parish. One eligible parish becomes Greek Catholic.',
 'rip_church_gc_curia_heading':'The Holy See and the Union',
 'rip_church_gc_curia_status':'[Root.GetChurchCuriaStatus]',
 'rip_church_gc_curia_good':'In communion with Rome',
 'rip_church_gc_curia_cold':'Roman support requires better relations',
 'rip_church_gc_curia_war':'At war with the Papal State',
 'rip_church_gc_curia_absent':'The Catholic Papal State is absent',
 'rip_church_gc_rome_resources':'Papal opinion: [Root.GetChurchPapalOpinion]\\nStanding: §Y[Root.rip_church_papal_standing.GetValue] / 100§!\\nMonthly growth: [Root.GetChurchCuriaRate]',
 'rip_church_gc_opinion_value':'§Y[Root.rip_church_papal_opinion.GetValue]§!',
 'rip_church_gc_opinion_negative':'§R[Root.rip_church_papal_opinion.GetValue]§!',
 'rip_church_gc_opinion_absent':'Unavailable',
 'rip_church_gc_rate_paused':'Paused',
 'rip_church_gc_controller_label':'Current Curia controller',
 'rip_church_gc_controller_name':'[rip_church_gc_controller.GetName]',
 'rip_church_gc_controller_none':'No current controller',
 'rip_church_gc_petitions_title':'Papal petitions',
 'rip_church_gc_curia_privilege':'Active Curia petition\\n§H[Root.GetChurchCuriaPrivilege]§!',
 'rip_church_gc_donate_button_tt':'Donate §Y100 ducats§! for §G+10 Papal Standing§! and +25 Papal opinion, decaying by 5 per year. Once every five years; requires a Catholic Papal State at peace with us and at most 90 Standing. With Emperor, half enters the Curia Treasury and half the Papal State; otherwise all 100 ducats go to the Papal State. This grants no vote or invested papal influence.',
 'rip_church_gc_donation_cost':'§Y100 ducats§!\\n§G+10 Standing§!\\n§G+25 Papal opinion§!',
 'rip_church_gc_deputation_button':'Send a deputation',
 'rip_church_gc_deputation_button_tt':'Send a diplomatic audience request to the Holy See. Costs §Y50 ducats§! and grants +25 opinion in both directions, decaying by 2 per year. Once every five years; no electoral rights or resource are gained.',
 'rip_church_gc_deputation_note':'§Y50¤ / 10 PA§!\\nFive-year interval; no vote',
 'rip_church_gc_icons_title':'Eastern devotional icons',
 'rip_church_gc_icon_liturgy':'Icon of the Divine Liturgy',
 'desc_rip_church_gc_icon_liturgy':'The Divine Liturgy in the Eastern rite, celebrated in communion with Rome: '+'+1 yearly prestige, +1 diplomatic reputation and +20% improve relations.',
 'rip_church_gc_icon_learning':'Icon of Eastern Learning',
 'desc_rip_church_gc_icon_learning':'Schools, scribes and printing in the Eastern tradition: -5% development cost and -5% technology cost.',
 'rip_church_gc_icon_charity':'Icon of Almsgiving',
 'desc_rip_church_gc_icon_charity':'Brotherhood alms and hospitals keep the peace in the parishes: -1 national unrest and -10% stability cost.',
 'rip_church_gc_icons_note':'One icon at a time · §Y20 PA§! · five years',
 'rip_church_gc_icon_liturgy_button':'Liturgy',
 'rip_church_gc_icon_liturgy_button_tt':'Activate the icon of the Divine Liturgy for five years. Costs §Y20 Patriarch Authority§!. +1 yearly prestige, +1 diplomatic reputation and +20% improve relations. Only one Greek Catholic icon can be active.',
 'rip_church_gc_icon_liturgy_state':'Liturgy',
 'rip_church_gc_icon_learning_button':'Learning',
 'rip_church_gc_icon_learning_button_tt':'Activate the icon of Eastern learning for five years. Costs §Y20 Patriarch Authority§!. -5% development cost and -5% technology cost. Only one Greek Catholic icon can be active.',
 'rip_church_gc_icon_learning_state':'Learning',
 'rip_church_gc_icon_charity_button':'Almsgiving',
 'rip_church_gc_icon_charity_button_tt':'Activate the icon of almsgiving for five years. Costs §Y20 Patriarch Authority§!. -1 national unrest and -10% stability cost. Only one Greek Catholic icon can be active.',
 'rip_church_gc_icon_charity_state':'Almsgiving',
 'rip_church_rite_help':RITE_HELP,
 'rip_church_rite_help_tt':RITE_HELP_TT,
})
DATA['rip_church_gc_curia_privilege_tt']='One Curia petition at a time; it can coexist with one local synod institution. Both slots last ten years.'
for key in ('icons_title','icons_note','deputation_note',
            'icon_liturgy_state','icon_learning_state','icon_charity_state'):
 DATA['rip_church_gc_'+key+'_tt']=DATA['rip_church_gc_'+key]
DATA['rip_church_gc_donate_button_tt']+='\\n[Root.GetChurchDonationState]'
DATA['rip_church_gc_donation_cost_tt']=DATA['rip_church_gc_donate_button_tt']
# Retired mechanics must not leave visible labels or scripted localization.
retired_fragments=(
 'communion','standing','curia','petition','donat','center','centre','network',
 'union_ring','latin_consent','course_range','policy_cost','policy_label',
 'east_button','rome_button','papal_support','legate','dynastic','gc_prestige',
 'church_tax','indulgence','usury','holy_war','controller_shield','pope_shield',
 'province_ring','province_union_access','patron_network')
retired_prefixes=(
 'rip_church_gc_balance_', 'rip_church_gc_rome_resources',
 'rip_church_gc_local_reserved', 'rip_church_gc_privilege_state',
 'rip_church_gui_parishes_heading', 'rip_church_union_seat',
 'rip_church_gc_middle', 'rip_church_gc_east', 'rip_church_gc_rome',
 'rip_church_ecumenism_button', 'rip_church_privileges_button')
live_curia_keys={
 'rip_church_gc_curia_heading','rip_church_gc_curia_heading_tt',
 'rip_church_gc_curia_status','rip_church_gc_curia_status_tt',
 'rip_church_gc_curia_good','rip_church_gc_curia_cold',
 'rip_church_gc_curia_war','rip_church_gc_curia_absent',
 'rip_church_gc_curia_privilege','rip_church_gc_curia_privilege_tt',
 'rip_church_gc_petitions_title',
 'rip_church_gc_petitions_title_tt','rip_church_gc_rome_resources',
 'rip_church_gc_rome_resources_tt','rip_church_gc_opinion_value',
 'rip_church_gc_opinion_negative','rip_church_gc_opinion_absent',
 'rip_church_gc_rate_paused','rip_church_gc_donate_label',
 'rip_church_gc_donate_button_tt','rip_church_gc_donation_cost',
 'rip_church_gc_donation_cost_tt','rip_church_gc_donation_state',
 'rip_church_gc_donation_ready','rip_church_gc_donation_wait',
 'rip_church_gc_donation_blocked','rip_church_gc_controller_label',
 'rip_church_gc_controller_label_tt','rip_church_gc_controller_name',
 'rip_church_gc_controller_none','rip_church_gc_pope_shield_tt',
 'rip_church_gc_controller_shield_tt','rip_church_opinion_gc_donation',
}
def keep_live_curia_key(key):
 # The Union centre network is retired; the Muscovite trade network is live.
 if key in {'rip_church_ro_network','rip_church_ro_network_tt',
            'rip_church_mission_network','rip_church_mission_network_desc',
            'rip_church_break_communion_title','rip_church_break_communion_desc'}: return True
 if key in live_curia_keys: return True
 if re.fullmatch(r'(?:desc_)?rip_church_gc_petition_(?:church_tax|blessing|indulgence|saint|usury|holy_war|legate|monopoly)(?:_(?:label|label_tt|button_tt))?',key):
  return True
 if re.fullmatch(r'rip_church_gc_(?:union|curia|parishes)_tab_(?:union|curia|parishes)(?:_tt)?',key):
  return True
 return False
for key in list(DATA):
 if (any(fragment in key.lower() for fragment in retired_fragments) or key.startswith(retired_prefixes)) and not keep_live_curia_key(key):
  del DATA[key]
for key in list(DATA):
 if key.startswith('rip_church_gui_') and not key.endswith('_tt'): DATA.setdefault(key+'_tt',DATA[key])

# The historical unions were signed by bishops under Catholic crowns and no crown changed its own
# faith. Where the adopter has no Catholic overlord the whole state takes the union, which is the
# mod's own departure from that record and is stated where the player acts.
STATE_UNION_ALT=('When an Orthodox realm holds no Catholic overlord, the sovereign adopts the Union for the whole state '
 'rather than leaving bishops to conclude accords under foreign crowns.')
# Shared mechanics cover several local church traditions, not one jurisdiction.
UNION_BISHOPS='The bishops of Brest, Uzhhorod, Peremyshl, Lviv and Lutsk each answer for their own flocks and customs.'
REGIONAL_UNION_NOTE='Communion with Rome embraces several distinct Ruthenian and Carpathian Eastern Catholic union traditions. '+UNION_BISHOPS
DATA.update({
 'convert_to_greek_catholic_decision_title':'Proclaim the Church Union',
 'rip_dec_union_parishes_tt':'Own at least three Orthodox provinces of Ruthenian, Belarusian or Rusyn culture, including their regional variants.',
 'convert_to_greek_catholic_decision_desc':STATE_UNION_ALT+' Bring our local hierarchy into communion with Rome while retaining its Byzantine rite. '+UNION_BISHOPS,
 'rip_church_gui_paths_title':'Local routes to communion',
 'rip_church_gui_paths_title_tt':REGIONAL_UNION_NOTE,
})
DATA['rip_church_gui_adopt_tt']+=' '+STATE_UNION_ALT
for key in ('rip_church_sponsor_union_desc','rip_church_gui_adopt_tt',
            'rip_church_gui_sponsor_tt'):
 DATA[key]+=' '+REGIONAL_UNION_NOTE
DATA['rip_church_sponsor_union_desc']+=' Envoys carry the settlement to one randomly chosen eligible core province across the realm.'
DATA['rip_church_florence_desc']+=' For a Catholic patron, completion brings one randomly chosen eligible Orthodox parish into the Union.'
for key in ('rip_church_gui_parishes_title_tt','rip_church_gui_parish_list_title_tt','rip_church_rite_help_tt'):
 DATA[key]+=' These Orthodox and Catholic tallies track provincial charters of protection rather than historical diocesan borders. '+REGIONAL_UNION_NOTE
ap=argparse.ArgumentParser(); ap.add_argument('--check',action='store_true'); args=ap.parse_args()
# Generated variable/modifier definitions may add display-only compensation IDs.
for p in sorted(q for q in (ROOT/'common/event_modifiers').glob('*.txt') if q.name.lower().startswith('rip_church')):
    for key in re.findall(r'(?m)^(\w+)\s*=\s*\{',p.read_text(encoding='utf-8-sig')):
        DATA.setdefault(key,key.removeprefix('rip_church_').replace('_',' ').title())
        DATA.setdefault('desc_'+key,'Part of the current ecclesiastical settlement. Numerical adjustments follow authority and orientation.')
def defined(name,rows):
    result=f'defined_text = {{\n name = {name}\n random = no\n'
    for trigger,key in rows:
        result+=f' text = {{ trigger = {{ {trigger} }} localisation_key = {key} }}\n'
    return result+'}\n'
custom=defined('GetChurchROStatus',[
 ('has_country_flag = rip_church_reconciliation_pending','rip_church_ro_reconciling'),
 ('has_country_flag = rip_church_ro_schismatic','rip_church_ro_schismatic'),
 ('OR = { has_country_modifier = suppression_old_believers has_country_modifier = orthodox_inquisition has_country_modifier = persecution_of_heretics has_country_modifier = forced_russification }','rip_church_ro_restricted_status'),
 ('has_country_modifier = rip_ro_synodal_government','rip_church_ro_synodal_status'),
 ('rip_church_ro_recognized = yes','rip_church_ro_recognized'),
 ('has_country_flag = rip_church_ro_provisional','rip_church_ro_provisional'),
 ('always = yes','rip_church_ro_unrecognized')])
custom+=defined('GetChurchRONodeLimit',[
 ('patriarch_authority = 0.65','rip_church_ro_two_nodes'),
 ('always = yes','rip_church_ro_one_node')])
DATA.update(rip_church_ro_two_nodes='2',rip_church_ro_one_node='1')
custom+=defined('GetChurchPrivilege',[(f'has_country_modifier = rip_church_gc_{key}',f'rip_church_gc_{key}') for key in ('infrastructure','coexistence')]+[('always = yes','rip_church_none')])
custom+=defined('GetChurchLocalInstitution',[
 ('has_country_modifier = rip_church_gc_infrastructure','rip_church_gc_infrastructure'),
 ('has_country_modifier = rip_church_gc_coexistence','rip_church_gc_coexistence'),
 ('always = yes','rip_church_none')])
custom+=defined('GetChurchCuriaStatus',[
 ('NOT = { rip_church_gc_rome_present = yes }','rip_church_gc_curia_absent'),
 ('war_with = PAP','rip_church_gc_curia_war'),
 ('PAP = { has_opinion = { who = ROOT value = 50 } }','rip_church_gc_curia_good'),
 ('always = yes','rip_church_gc_curia_cold')])
# The custom GUI reparses nested property expressions returned by defined_text,
# including the quoted form used by some vanilla event texts. Runtime testing
# confirms literal readouts work here. Papal opinion is bounded to -200..200.
opinion_rows=[('NOT = { rip_church_gc_rome_present = yes }','rip_church_gc_opinion_absent')]
for value in range(200,-201,-1):
 key='rip_church_papal_opinion_'+('minus_'+str(-value) if value<0 else str(value))
 DATA[key]=('§R' if value<0 else '§Y')+str(value)+'§!'
 opinion_rows.append((f'check_variable = {{ which = rip_church_papal_opinion value = {value} }}',key))
custom+=defined('GetChurchPapalOpinion',opinion_rows+[('always = yes','rip_church_papal_opinion_minus_200')])
for key in ('rip_church_gc_opinion_value','rip_church_gc_opinion_negative'):
 DATA.pop(key,None)
custom+=defined('GetChurchCuriaController',[
 ('has_global_flag = rip_church_gc_controller_known event_target:rip_church_gc_controller = { is_papal_controller = yes }','rip_church_gc_controller_name'),
 ('always = yes','rip_church_gc_controller_none')])
custom+=defined('GetChurchRiteStatus',[
 ('has_province_flag = rip_church_rite_recognized','rip_church_rite_recognized'),
 ('always = yes','rip_church_rite_unrecognized')])
custom+=defined('GetChurchRiteBadge',[
 ('has_province_flag = rip_church_rite_recognized','rip_church_rite_badge_yes'),
 ('always = yes','rip_church_rite_badge_no')])
custom+=defined('GetChurchRiteEffects',[
 ('has_province_flag = rip_church_rite_recognized owner = { has_country_flag = rip_church_ecumenical } had_province_flag = { flag = rip_church_rite_recognized days = 3650 }','rip_church_rite_effects_ecumenical_open'),
 ('has_province_flag = rip_church_rite_recognized owner = { has_country_flag = rip_church_ecumenical }','rip_church_rite_effects_ecumenical'),
 ('has_province_flag = rip_church_rite_recognized had_province_flag = { flag = rip_church_rite_recognized days = 3650 }','rip_church_rite_effects_active_open'),
 ('has_province_flag = rip_church_rite_recognized','rip_church_rite_effects_active'),
 ('owner = { has_country_flag = rip_church_ecumenical }','rip_church_rite_effects_offer_ecumenical'),
 ('always = yes','rip_church_rite_effects_offer')])
for key in ('war','mercy','building','mission'):
    # Mission also needs the price of the first node in the pool: without it the network would start
    # with nothing to found a node with, and its own upkeep would eat the income that could save for one.
    need=20 if key=='mission' else 10
    suffix='_mission' if key=='mission' else ''
    custom+=defined('GetChurchIcon'+key.title()+'Action',[
        (f'has_country_flag = rip_church_icon_{key}','rip_church_ro_action_active'),
        (f'NOT = {{ check_variable = {{ which = muscovy_fervor value = {need} }} }}','rip_church_ro_action_fuel'+suffix),
        ('NOT = { rip_church_ro_slot_available = yes }','rip_church_ro_action_slot'),
        (f'has_country_flag = rip_church_icon_{key}_used NOT = {{ had_country_flag = {{ flag = rip_church_icon_{key}_used days = 365 }} }}','rip_church_ro_action_cooldown'),
        ('always = yes','rip_church_ro_action_ready')])
    custom+=defined('GetChurchIcon'+key.title()+'Access',[
        (f'has_country_flag = rip_church_icon_{key}','rip_church_icon_can_deactivate'),
        (f'NOT = {{ check_variable = {{ which = muscovy_fervor value = {need} }} }}','rip_church_icon_no_fuel'+suffix),
        ('NOT = { rip_church_ro_slot_available = yes }','rip_church_icon_no_slot'),
        (f'has_country_flag = rip_church_icon_{key}_used NOT = {{ had_country_flag = {{ flag = rip_church_icon_{key}_used days = 365 }} }}','rip_church_icon_cooldown'),
        ('always = yes','rip_church_icon_can_activate')])
custom+=defined('GetChurchSlotState',[
 ('rip_church_gc_has_privilege = yes','rip_church_gui_slot_used'),('always = yes','rip_church_gui_slot_free')])
custom+=defined('GetChurchCoexistenceState',[
 ('has_country_flag = rip_church_ecumenical','rip_church_gui_coexistence_ecumenical'),
 ('has_country_modifier = rip_church_gc_coexistence','rip_church_gui_coexistence_active'),('always = yes','rip_church_gui_coexistence_local')])
custom+=defined('GetChurchUnionPathState',[
 ('religion = orthodox','rip_church_gui_path_orthodox'),('has_country_flag = rip_church_supports_union','rip_church_gui_path_patron'),('always = yes','rip_church_gui_path_catholic')])
custom+=defined('GetChurchUnionPathIdentity',[
 ('religion = orthodox','rip_church_gui_identity_orthodox'),('always = yes','rip_church_gui_identity_catholic')])
custom+=defined('GetChurchFlorenceProgress',[
 ('has_country_flag = rip_church_florentine_union','rip_church_gui_florence_done'),
 ('has_country_flag = rip_church_florence_pending had_country_flag = { flag = rip_church_florence_pending days = 1825 }','rip_church_gui_florence_due'),
 ('has_country_flag = rip_church_florence_pending','rip_church_gui_florence_wait'),('always = yes','rip_church_gui_florence_none')])
custom+=defined('GetChurchRiteFamily',[('religion = catholic','rip_church_gui_rite_latin'),('always = yes','rip_church_gui_rite_eastern')])
custom+=defined('GetChurchPatronState',[
 ('has_country_flag = rip_church_supports_union','rip_church_gui_patron_active'),
 ('always = yes','rip_church_gui_patron_inactive')])
custom+=defined('GetChurchParishRegisterState',[
 ('OR = { check_variable = { which = rip_church_gui_eastern_parishes value = 1 } check_variable = { which = rip_church_gui_latin_parishes value = 1 } }','rip_church_gui_parish_register_active'),
 ('always = yes','rip_church_gui_parish_register_empty')])
outputs={}
# Retire generated strings for the removed Communion scale, paid Curia
# petition/control economy and artificial Union-centre rings. The current
# fixed-price Holy See gift is a separate diplomatic action, not that economy.
for key in list(DATA):
    if (key.startswith(('rip_church_gc_petition_', 'desc_rip_church_gc_petition_',
                        'rip_church_gc_donation_', 'rip_church_gc_donate_',
                        'rip_church_gui_ring_', 'rip_church_standing_rate_'))
            or key in {'rip_church_gc_curia_privilege', 'rip_church_gc_curia_privilege_tt',
                       'rip_church_gc_donation', 'rip_church_gc_donation_tt',
                       'rip_church_gc_orientation',
                       'rip_church_gc_orientation_tt', 'rip_church_gc_petitions_title',
                       'rip_church_gc_petitions_title_tt', 'rip_church_gc_rate_paused',
                       'rip_church_gc_rome_resources', 'rip_church_gc_rome_resources_tt',
                       'rip_church_gc_blessing', 'desc_rip_church_gc_blessing',
                       'rip_church_gc_church_tax', 'desc_rip_church_gc_church_tax',
                       'rip_church_gc_holy_war', 'desc_rip_church_gc_holy_war',
                       'rip_church_gc_saint', 'desc_rip_church_gc_saint',
                       'rip_church_gc_usury', 'desc_rip_church_gc_usury',
                       'rip_church_gc_monopoly', 'desc_rip_church_gc_monopoly',
                       'rip_church_gc_legate', 'desc_rip_church_gc_legate',
                       'rip_church_gc_dynastic', 'desc_rip_church_gc_dynastic',
                       'rip_church_gc_prestige', 'desc_rip_church_gc_prestige'}):
        del DATA[key]
# The nine retired petition modifiers survive as empty stubs so the one-time old-save cleanup
# can name them (common/event_modifiers/RIP_church_retired_modifiers.txt); they need a label.
for key in ('legate', 'dynastic', 'prestige', 'church_tax', 'blessing',
            'usury', 'holy_war', 'saint', 'monopoly'):
    DATA['rip_church_gc_' + key] = 'Former curial grant'
    DATA['desc_rip_church_gc_' + key] = 'An earlier curial concession that has lapsed and confers no further effect.'
DATA.update({
    'rip_church_gui_slot_state_tt':
        'Eastern foundations and coexistence share one ten-year local synod slot. Opening the synod is free.',
    'rip_church_opinion_synod_schools': 'Synodal cooperation in education',
    'rip_church_opinion_synod_compact': 'Synodal guarantees of coexistence',
    'rip_church_gui_slot_free_tt': 'Local synod institution: §G0 / 1§!',
    'rip_church_gui_slot_used_tt': 'Local synod institution: §Y1 / 1§!',
    'rip_church_gc_infrastructure_button_tt':
        'Costs 7 Patriarch Authority and 75 ducats. For ten years: -10% state maintenance and +5% clergy loyalty equilibrium. Immediately lowers autonomy by 5 in controlled Greek Catholic core cities. Peaceful Greek Catholic neighbours gain +10 opinion of us for ten years.',
    'rip_church_gc_coexistence_button_tt':
        'Costs 7 Patriarch Authority and 100 ducats; requires a controlled Orthodox, Russian Orthodox or Catholic city with guaranteed community rights. Immediately grants +5 autonomy to each such community. For ten years: -0.5 national unrest, +10% improve relations and +15 opinion of us from peaceful Christian neighbours which do not oppose the Union.',
    'rip_church_gc_pope_shield_tt':
        'The Catholic Papal State. Click to open its country view. Opinion of us: [Root.GetChurchPapalOpinion].',
    'rip_church_gc_curia_note':
        'Rome is recorded here as a diplomatic contact. No standing, votes, or offices are conferred.',
    'rip_church_gc_curia_note_tt':
        'The Catholic Papal State is our diplomatic contact in Rome. Papal opinion and communion with Rome grant no cardinalship, Curia vote, conclave seat or electoral voice.',
    'rip_church_gc_deputation_button_tt':
        'Send a diplomatic audience request to the Holy See. Costs §Y50 ducats§! and grants +25 opinion in both directions, decaying by 2 per year. Once every five years; no electoral rights or resource are gained.',
    'rip_church_gc_deputation_note':
        'Cooldown: §Y5 years§!\\nRequires: Catholic Papal State, peace, and §Y50 ducats§!\\nEffect: +25 opinion in both directions, decaying by 2 per year; diplomatic contact only.',
    'rip_church_gc_help':
        'Use the local synod and devotional icons. Select an owned province to guarantee its community rights.\\nHover buttons for costs and conditions.',
    'rip_church_withdraw_union_support_desc':
        "End the Catholic crown's patronage of the Union. Existing parish faiths do not change; earlier foundation and negotiation payments are not refunded.",
    'rip_church_oppose_union_desc':
        'Adopt or lift official state opposition to the Union, straining relations with Greek Catholic courts and stiffening parish resistance.',
    'rip_church_oppose_union_tt':
        'Costs §Y25 DIP§! and may be changed once every §Y5 years§!. Opposition adds §R-10§! mutual opinion with Greek Catholic states and slows Union conversion targeting.',
    'rip_church_reconcile_tt':
        'Costs §Y100 DIP§! and §Y20 Authority§!. Requires §Y5 years§! of negotiations, peace, and §Y1 stability§!; triggers §Y10 years§! of internal discontent upon completion.',
    'rip_church_recognize_rite_button_tt': RITE_BUTTON_TT,
})
DATA.update({
 'rip_church_gui_communion_cell':'§WCommunion§!\\n§GIn communion with Rome§!',
 'rip_church_gui_rite_cell':'§WCommunity rights§!\\n§bProvince by province§!',
 'rip_church_gui_count_eastern':'Eastern communities: [Root.GetChurchEasternCount]',
 'rip_church_gui_count_latin':'Latin communities: [Root.GetChurchLatinCount]',
 'rip_church_gui_count_eastern_tt':'Open the community register. Tallies provincial charters of protection rather than exact canonical parish rolls or voluntary assent to the Union.',
 'rip_church_gui_count_latin_tt':'Open the community register. Tallies provincial charters of protection rather than exact canonical parish rolls or voluntary assent to the Union.',
 'rip_church_gui_zero_count':'§R0§!',
 'rip_church_gui_eastern_count_value':'§Y[Root.rip_church_gui_eastern_parishes.GetValue]§!',
 'rip_church_gui_latin_count_value':'§Y[Root.rip_church_gui_latin_parishes.GetValue]§!',
 'rip_church_gui_ecumenism_state':'§WEcumenism§!\\n[Root.GetChurchEcumenismAccess]',
 'rip_church_gui_policy_locked':'§RLocked§!',
 'rip_church_gui_policy_ready':'§GAvailable§!',
 'rip_church_gui_policy_done':'§GEstablished§!',
 'rip_church_gui_slot_free':'Local Synod\\n§R0§! / §Y1§!',
 'rip_church_gui_slot_used':'Local Synod\\n§G1§! / §Y1§!',
 'rip_church_gc_icons_note':'One icon · §Y20§! PA · §Y5§! years',
 'rip_church_gc_curia_heading':'§WHOLY SEE§!',
 'rip_church_gc_curia_note':'Papal opinion:\\n[Root.GetChurchPapalOpinion]\\n§bContact only§!',
 'rip_church_gc_deputation_button':'Eastern deputation',
 'rip_church_gui_contact_cost':'§Y50§! ducats',
 'rip_church_gui_contact_peace':'§YPeace§!',
 'rip_church_gui_contact_rome':'§YCatholic§!\\nPapal State',
 'rip_church_gui_contact_cooldown':'§Y5§! years',
 'rip_church_gui_contact_history':'[Root.GetChurchContactHistory]',
 'rip_church_gui_contact_none':'§bNo deputation sent§!',
 'rip_church_gui_contact_recent':'§bDeputation sent · cooldown active§!',
 'rip_church_gui_contact_ready':'§GFive-year interval completed§!',
 'rip_church_gui_register_columns':'§WProvince          Rite          Status          Action§!',
 'rip_church_gui_parish_register_empty':'§bNo community rights guaranteed§!',
 'rip_church_gui_parish_register_active':'§bCommunity rights are guaranteed in some of our provinces.§!\\nSelect a province to inspect or revoke its guarantee.',
})
custom+=defined('GetChurchEcumenismAccess',[
 ('has_country_flag = rip_church_ecumenical','rip_church_gui_policy_done'),
 ('rip_church_can_ecumenism = yes','rip_church_gui_policy_ready'),
 ('always = yes','rip_church_gui_policy_locked')])
custom+=defined('GetChurchContactHistory',[
 ('NOT = { has_country_flag = rip_church_gc_deputation_sent }','rip_church_gui_contact_none'),
 ('had_country_flag = { flag = rip_church_gc_deputation_sent days = 1825 }','rip_church_gui_contact_ready'),
 ('always = yes','rip_church_gui_contact_recent')])
# Live readouts use trigger-backed localization, never dynamic button labels.
DATA.update({
 'rip_church_gui_shared_status':'§GIn communion§! · Rome: [Root.GetChurchPapalOpinion] · PA: [Root.GetChurchAuthorityReadout]',
 'rip_church_gui_count_eastern_value':'Eastern: [Root.GetChurchEasternCount]',
 'rip_church_gui_count_latin_value':'Latin: [Root.GetChurchLatinCount]',
 'rip_church_gui_rite_cell':'§WCommunity rights§!\\n§YProvince by province§!',
 'rip_church_gui_rite_cell_tt':'Each community keeps its own religion and local agreement. Guaranteeing rights does not convert nearby provinces or bring any province into the Union.',
 'rip_church_gui_slot_free':'Slots used\\n§R0§! / §Y1§!',
 'rip_church_gui_slot_used':'Slots used\\n§Y1§! / §Y1§!',
 'rip_church_gc_curia_note_tt':'The Catholic Papal State is our diplomatic contact in Rome. Papal opinion and communion with Rome grant no cardinalship, Curia vote, conclave seat or electoral voice.',
 'rip_church_rite_panel_hide_button':'Hide',
 'rip_church_rite_panel_hide_button_tt':'Hide this province panel. Select this province and use Community Rights in the state window to show it again.',
 'rip_church_rite_panel_show_button':'Community Rights',
 'rip_church_rite_panel_show_button_tt':'Show the community rights panel for this province.',
 'rip_church_gui_ecumenism_reason':'[Root.GetChurchEcumenismReason]',
 'rip_church_gui_contact_cost':'§Y50 ducats§! · §G+25 mutual opinion§! · every 5 years',
 'rip_church_gui_contact_peace':'Peace: [Root.GetChurchMissionPeace]',
 'rip_church_gui_contact_rome':'Rome: [Root.GetChurchMissionRome]',
 'rip_church_gui_contact_cooldown':'Cooldown: [Root.GetChurchMissionCooldown]',
 'rip_church_gui_contact_history':'[Root.GetChurchMissionReason]',
 'rip_church_gui_recognition_cost':'§Y1 ADM per development§! · lasts at least ten years\\nOwned, controlled Orthodox, Muscovite Orthodox or Catholic city. Its religion does not change.',
 'rip_church_gui_recognition_reason':'[Root.GetChurchRecognitionReason]',
 'rip_church_gui_parish_register_empty':'§WNo community rights are guaranteed.§!\\n\\nA guarantee protects a province\'s rite and clergy and removes its religious-unity penalty, at the price of lower tax and levies. It does not convert the province.',
 'rip_church_gui_register_columns':'[Root.GetChurchRegisterColumns]',
 'rip_church_gui_register_header_empty':'§WProvince          Rite          Status§!',
 'rip_church_gui_register_header_full':'§WProvince          Rite          Status          Action§!',
 'rip_church_gc_icons_note':'Cost: §Y20 PA§! · Duration: §Y5 years§! · One active; no replacement',
})
def ui_readout(name,rows):
 global custom
 pairs=[]
 for i,(gate,label) in enumerate(rows):
  key='rip_church_readout_'+name.lower()+'_'+str(i)
  DATA[key]=label
  pairs.append((gate,key))
 custom+=defined(name,pairs)
ui_readout('GetChurchAuthorityReadout',[
 (f'patriarch_authority = {i/100:.2f}',f'§Y{i}%§!') for i in range(100,-1,-1)])
# ---- Muscovite Church window readouts.
# A direct [Root.<variable>.GetValue] prints nothing in this GUI while the variable has never been
# set, and the window is opened before the first monthly refresh: players saw 'Fervor: / 100' and
# 'Active policies: /'. Every number is a literal defined_text ladder instead. check_variable reads
# an unset variable as 0, so each ladder still returns a number. A leaf carries its own colour:
# a colour code ends at the next one, so the outer text keeps none of its own around a ladder.
def ro_ladder(name,variable,top,leaf,floor=0):
 ui_readout(name,[(f'check_variable = {{ which = {variable} value = {n} }}',leaf(n)) for n in range(top,floor,-1)]
                 +[('always = yes',leaf(floor))])
def signed_green(n): return f'§G+{n}§!' if n else '§g0§!'
ro_ladder('GetChurchROFervor','muscovy_fervor',100,lambda n:f'§Y{n}§!' if n>=10 else f'§R{n}§!')
ro_ladder('GetChurchROReformDesire','rip_ro_reform_desire',125,
          lambda n:f'§R{n}§!' if n>100 else f'§Y{n}§!')
ro_ladder('GetChurchROBase','rip_church_fervor_base',9,signed_green)
ro_ladder('GetChurchRONodeIncome','rip_church_node_income',9,signed_green)
ro_ladder('GetChurchROUpkeep','rip_church_fervor_cost',30,lambda n:f'§R-{n}§!' if n else '§g0§!')
ro_ladder('GetChurchROPolicies','rip_church_icons',9,lambda n:f'§Y{n}§!')
ro_ladder('GetChurchROCapacity','rip_church_capacity',9,lambda n:f'§Y{n}§!',floor=1)   # authority always grants one slot
ro_ladder('GetChurchRONodes','funded_nodes_count',9,lambda n:f'§Y{n}§!')
# Holy Cities Register: the years of each sacred myth, 0..30. The old bar text read
# [Root.rip_ro_myth_years_<city>.GetValue] and printed '/30 yrs' with no number until the first yearly pulse
# had set the variable. Zero is red, a matured myth (30) green, the years between yellow.
for city in ('novgorod','moscow','kyiv','constantinople','jerusalem'):
 ro_ladder('GetRipRoMythYears'+city.title(),f'rip_ro_myth_years_{city}',30,
           lambda n:'§G30§!' if n==30 else '§R0§!' if n==0 else f'§Y{n}§!')
# The register row says how many years are left, and below it what is holding the count. The five sees share the
# strings. The protection rule is rip_ro_holy_city_<city>_protected, the same trigger the yearly pulse reads, so
# the row cannot say "counting" while the pulse skips the see.
DATA['rip_ro_myth_left_0']='§GMatured§!'
DATA['rip_ro_myth_left_1']='§Y1§! year left'
for n in range(2,31):
 DATA[f'rip_ro_myth_left_{n}']=f'§Y{n}§! years left'
DATA['rip_ro_myth_state_active']='§GBonus active§!'
DATA['rip_ro_myth_state_counting']='§GCounting§!'
DATA['rip_ro_myth_state_war']='§RPaused: war§!'
DATA['rip_ro_myth_state_faith']='§RPaused: faith§!'
DATA['rip_ro_myth_why_active']='§GThe myth has matured: its bonus is active.§!'
DATA['rip_ro_myth_why_counting']='§GCounting: the see is protected now.§!'
DATA['rip_ro_myth_why_war']='§RPaused: the see is Orthodox, but its owner is at war with us, or is neither our subject nor an Orthodox ally.§!'
DATA['rip_ro_myth_why_faith']='§RPaused: the see is not ours, and its faith is neither Orthodox nor Muscovite Orthodox.§!'
for city,province in (('novgorod',310),('moscow',295),('kyiv',280),('constantinople',151),('jerusalem',379)):
 variable=f'rip_ro_myth_years_{city}'
 custom+=defined('GetRipRoMythLeft'+city.title(),
  [(f'check_variable = {{ which = {variable} value = {done} }}',f'rip_ro_myth_left_{30-done}') for done in range(30,0,-1)]
  +[('always = yes','rip_ro_myth_left_30')])
 # Order matters: a matured myth first, then the live count, then the two things that stop it. An Orthodox see
 # that is not protected can only be held by a country at war with us.
 holds=((f'OR = {{ has_country_flag = rip_ro_myth_complete_{city} check_variable = {{ which = {variable} value = 30 }} }}','active'),
        (f'rip_ro_holy_city_{city}_protected = yes','counting'),
        (f'{province} = {{ OR = {{ religion = orthodox religion = russian_orthodox }} }}','war'),
        ('always = yes','faith'))
 for kind in ('state','why'):
  custom+=defined('GetRipRoMyth'+kind.title()+city.title(),[(gate,f'rip_ro_myth_{kind}_{what}') for gate,what in holds])
# Net monthly change is signed: climb from +15 down through 0 to -29, then clamp.
ro_net=[(f'check_variable = {{ which = rip_church_fervor_net value = {n} }}',f'§G+{n}§!') for n in range(15,0,-1)]
ro_net.append(('check_variable = { which = rip_church_fervor_net value = 0 }','§Y0§!'))
ro_net+=[(f'check_variable = {{ which = rip_church_fervor_net value = -{n} }}',f'§R-{n}§!') for n in range(1,30)]
ui_readout('GetChurchRONet',ro_net+[('always = yes','§R-30§!')])
# The name of a policy turns green while it is on.
for key,label in (('war','Military'),('mercy','Mercy'),('building','Building'),('mission','Mission')):
 ui_readout('GetChurchIcon'+key.title()+'Name',[(f'has_country_flag = rip_church_icon_{key}',f'§G{label}§!'),('always = yes',label)])
# Why funding is shut, in the order the player meets the gates; mirrors rip_church_node_*_can_open.
ui_readout('GetChurchRONodeHint',[
 ('NOT = { has_country_flag = rip_church_icon_mission }','§RSwitch on the Mission policy first§!'),
 ('NOT = { has_dlc = "Cradle of Civilization" }','§RRequires the Cradle of Civilization DLC§!'),
 ('OR = { check_variable = { which = funded_nodes_count value = 2 } AND = { check_variable = { which = funded_nodes_count value = 1 } NOT = { patriarch_authority = 0.65 } } }',
  '§YNode limit reached: close a node to fund another§!'),
 ('NOT = { check_variable = { which = muscovy_fervor value = 10 } }','§RA node costs 10 Fervor§!'),
 ('NOT = { rip_church_ro_can_open_network_menu = yes }','§RNo trade node qualifies yet§!'),
 ('always = yes','§GA node can be funded now§!')])
# The three steps, each a line the player can act on. Green: done. Yellow: do this next. Red: blocked, and why.
ui_readout('GetChurchROStep1',[
 ('has_country_flag = rip_church_icon_mission','§G1. Mission policy is on§!'),
 ('NOT = { check_variable = { which = muscovy_fervor value = 20 } }','§R1. Mission needs 20 Fervor: 10 + a node§!'),
 ('NOT = { rip_church_ro_slot_available = yes }','§R1. Mission needs a free policy slot§!'),
 ('has_country_flag = rip_church_icon_mission_used NOT = { had_country_flag = { flag = rip_church_icon_mission_used days = 365 } }','§R1. Mission is on cooldown§!'),
 ('always = yes','§Y1. Switch on the Mission policy above§!')])
ui_readout('GetChurchROStep2',[
 ('check_variable = { which = funded_nodes_count value = 2 }','§G2. Two nodes: +6 Fervor/month§!'),
 ('check_variable = { which = funded_nodes_count value = 1 } patriarch_authority = 0.65','§Y2. 1 node funded, 1 more allowed§!'),
 ('check_variable = { which = funded_nodes_count value = 1 }','§G2. Node funded: +3 Fervor/month§!'),
 ('NOT = { has_country_flag = rip_church_icon_mission }','§g2. Fund a node, after Mission§!'),
 ('NOT = { has_dlc = "Cradle of Civilization" }','§R2. Needs Cradle of Civilization§!'),
 ('NOT = { check_variable = { which = muscovy_fervor value = 10 } }','§R2. A node costs 10 Fervor§!'),
 ('NOT = { rip_church_ro_can_open_network_menu = yes }','§R2. No trade node qualifies yet§!'),
 ('always = yes','§Y2. Fund a trade node: 10 Fervor§!')])
ui_readout('GetChurchROStep3',[
 ('check_variable = { which = funded_nodes_count value = 1 }','§Y3. In the funded node, choose Missionary Network§!'),
 ('always = yes','§g3. Then choose Missionary Network in that node§!')])
ui_readout('GetChurchEcumenismReason',[
 ('has_country_flag = rip_church_ecumenical','§GSettlement established§!'),
 ('NOT = { religion = greek_catholic }','§RRequires Greek Catholic faith§!'),
 ('NOT = { had_country_flag = { flag = rip_church_union_founded days = 7300 } }','§RRequires 20 years of Union§!'),
 ('has_country_flag = rip_church_forced_integration NOT = { had_country_flag = { flag = rip_church_forced_integration days = 3650 } }','§R10 years since forced integration§!'),
 ('NOT = { stability = 2 }','§RRequires stability +2§!'),
 ('is_at_war = yes','§RRequires peace§!'),
 ('NOT = { any_owned_province = { religion = orthodox has_province_flag = rip_church_rite_recognized } }','§RGuarantee rights of an Orthodox community§!'),
 ('NOT = { any_owned_province = { religion = catholic has_province_flag = rip_church_rite_recognized } }','§RGuarantee rights of a Catholic community§!'),
 ('NOT = { any_country = { religion = orthodox alliance_with = ROOT has_opinion = { who = ROOT value = 100 } } }','§ROrthodox ally: opinion +100§!'),
 ('always = yes','§GAll requirements met§!')])
ui_readout('GetChurchMissionCost',[('treasury = 50','§G50 ducats§!'),('always = yes','§R50 ducats needed§!')])
ui_readout('GetChurchMissionPeace',[('is_at_war = no','§GYes§!'),('always = yes','§RNo§!')])
ui_readout('GetChurchMissionRome',[('rip_church_gc_rome_present = yes','§GCatholic Rome§!'),('always = yes','§RUnavailable§!')])
ui_readout('GetChurchMissionCooldown',[
 ('NOT = { has_country_flag = rip_church_gc_deputation_sent }','§GReady§!'),
 ('had_country_flag = { flag = rip_church_gc_deputation_sent days = 1825 }','§GReady§!'),
 ('always = yes','§RWait 5 years§!')])
ui_readout('GetChurchMissionReason',[
 ('NOT = { religion = greek_catholic }','§RRequires Greek Catholic faith§!'),
 ('NOT = { rip_church_gc_rome_present = yes }','§RRequires a Catholic Papal State§!'),
 ('is_at_war = yes','§REnd the war before sending a deputation§!'),
 ('NOT = { treasury = 50 }','§RRequires 50 ducats§!'),
 ('rip_church_gc_can_depute_to_curia = yes','§GDeputation available§!'),
 ('had_country_flag = { flag = rip_church_gc_deputation_sent days = 1460 }','§RAvailable again in under 1 year§!'),
 ('had_country_flag = { flag = rip_church_gc_deputation_sent days = 1095 }','§RAvailable again in 1-2 years§!'),
 ('had_country_flag = { flag = rip_church_gc_deputation_sent days = 730 }','§RAvailable again in 2-3 years§!'),
 ('had_country_flag = { flag = rip_church_gc_deputation_sent days = 365 }','§RAvailable again in 3-4 years§!'),
 ('always = yes','§RAvailable again in 4-5 years§!')])
ui_readout('GetChurchGiftReason',[
 ('NOT = { religion = greek_catholic }','§RRequires Greek Catholic faith§!'),
 ('NOT = { rip_church_gc_rome_present = yes }','§RRequires a Catholic Papal State§!'),
 ('is_at_war = yes','§REnd the war before sending a gift§!'),
 ('NOT = { treasury = 100 }','§RRequires 100 ducats§!'),
 ('rip_church_gc_can_offer_gift_to_holy_see = yes','§GGift available§!'),
 ('had_country_flag = { flag = rip_church_gc_holy_see_gift_sent days = 1460 }','§RAvailable again in under 1 year§!'),
 ('had_country_flag = { flag = rip_church_gc_holy_see_gift_sent days = 1095 }','§RAvailable again in 1-2 years§!'),
 ('had_country_flag = { flag = rip_church_gc_holy_see_gift_sent days = 730 }','§RAvailable again in 2-3 years§!'),
 ('had_country_flag = { flag = rip_church_gc_holy_see_gift_sent days = 365 }','§RAvailable again in 3-4 years§!'),
 ('always = yes','§RAvailable again in 4-5 years§!')])
# Each condition is independent, so tooltips can show every unmet requirement.
DATA['rip_church_requirement_met']='£yes£ §GMet§!'
DATA['rip_church_requirement_missing']='£no£ §RMissing§!'
for name,gate in (
 ('Faith','religion = greek_catholic'),
 ('SettlementOpen','NOT = { has_country_flag = rip_church_ecumenical }'),
 ('UnionYears','had_country_flag = { flag = rip_church_union_founded days = 7300 }'),
 ('Integration','OR = { NOT = { has_country_flag = rip_church_forced_integration } had_country_flag = { flag = rip_church_forced_integration days = 3650 } }'),
 ('Stability','stability = 2'),
 ('Peace','is_at_war = no'),
 ('OrthodoxRights','any_owned_province = { religion = orthodox has_province_flag = rip_church_rite_recognized }'),
 ('CatholicRights','any_owned_province = { religion = catholic has_province_flag = rip_church_rite_recognized }'),
 ('OrthodoxAlly','any_country = { religion = orthodox alliance_with = ROOT has_opinion = { who = ROOT value = 100 } }'),
 ('Capacity','patriarch_authority = 0.07'),
 ('IconFree','NOT = { rip_church_gc_has_active_icon = yes }'),
 ('SynodFree','NOT = { rip_church_gc_has_privilege = yes }'),
 ('Treasury50','treasury = 50'),
 ('Treasury75','treasury = 75'),
 ('Treasury100','treasury = 100'),
 ('SynodCommunity','any_owned_province = { rip_church_gc_synod_community = yes }'),
 ('Rome','rip_church_gc_rome_present = yes'),
 ('DeputationCooldown','OR = { NOT = { has_country_flag = rip_church_gc_deputation_sent } had_country_flag = { flag = rip_church_gc_deputation_sent days = 1825 } }'),
 ('GiftCooldown','OR = { NOT = { has_country_flag = rip_church_gc_holy_see_gift_sent } had_country_flag = { flag = rip_church_gc_holy_see_gift_sent days = 1825 } }'),
):
 custom+=defined('GetChurchCheck'+name,[(gate,'rip_church_requirement_met'),('always = yes','rip_church_requirement_missing')])
ui_readout('GetChurchRecognitionReason',[
 ('NOT = { religion = greek_catholic }','§RRequires Greek Catholic faith§!'),
 ('NOT = { any_owned_province = { is_city = yes controlled_by = owner OR = { religion = orthodox religion = russian_orthodox religion = catholic } NOT = { has_province_flag = rip_church_rite_recognized } } }','§RNo eligible controlled community§!'),
 ('NOT = { any_owned_province = { rip_church_can_recognize_rite = yes } }','§RInsufficient ADM for an eligible community§!'),
 ('always = yes','§YSelect a province; guarantee its community rights in the province panel§!')])
custom+=defined('GetChurchRegisterColumns',[
 ('any_owned_province = { has_province_flag = rip_church_rite_recognized }','rip_church_gui_register_header_full'),
 ('always = yes','rip_church_gui_register_header_empty')])
for key,label in (('liturgy','Liturgy'),('learning','Learning'),('charity','Almsgiving')):
 ui_readout('GetChurchDevotional'+key.title(),[
  (f'has_country_modifier = rip_church_gc_icon_{key}',label+'\\n§GActive§!'),
  ('rip_church_gc_has_active_icon = yes',label+'\\n§RAnother icon active§!'),
  ('NOT = { patriarch_authority = 0.07 }',label+'\\n§RRequires 7 PA§!'),
  ('always = yes',label+'\\n§YAvailable§!')])
 DATA['rip_church_gc_icon_'+key+'_state']='[Root.GetChurchDevotional'+key.title()+']'
 DATA['rip_church_gc_icon_'+key+'_state_tt']=DATA['rip_church_gc_icon_'+key+'_button_tt']
DATA['rip_church_gui_ecumenism_reason_tt']='[Root.GetChurchEcumenismReason]\\n'+DATA['rip_church_gui_ecumenism_tt']
# PA is reused as a local administrative resource, not universal UGCC authority.
GC_CAPACITY_HELP=('§YHierarchical Capacity (HC)§! measures the administrative strength of our local Eastern hierarchy (0–100), '
 'distinct from papal standing or a single unified patriarchate.\\n\\n'
 '§YGain§!\\n+2.5 HC per year (about +0.208 per month) from the Greek Catholic state religion. '
 'Country-specific decisions, events and mission rewards may also change it.\\n\\n'
 '§YIcon§!: one at a time, 7 HC, five years.\\n'
 'Liturgy grants +1 yearly prestige, +1 diplomatic reputation and +20% improve relations.\\n'
 'Learning grants -5% development cost and -5% technology cost.\\n'
 'Almsgiving grants -1 global unrest and -10% stability cost.\\n\\n'
 '§YLocal synod§!: ten years.\\n'
 '7 HC plus 75 ducats for Foundations: -10% state maintenance, +5% church loyalty, -5% local autonomy in owned Greek Catholic core cities.\\n'
 '7 HC plus 100 ducats for Coexistence: -0.5 global unrest, +10% improve relations, +5% local autonomy in recognized non-Greek-Catholic communities.\\n\\n'
 '§YParish visit§!\\nA parish visit costs 2 HC, 100 ducats and 25 ADM, once per ten years: +1% local missionary strength or -1 local unrest '
 'in one eligible province, and -5% local tax for ten years.\\n\\n'
 '§YEffect§!\\nIt changes in five-point bands. At 100 HC the net country effects are 0% global missionary strength and 0% church influence; '
 'owned Greek Catholic provinces have -0.375 local unrest and 0% local manpower.')
# Native EU4 1.37.5 modifiers multiply the exact authority fraction. The RIP
# country/province modifiers compensate the fraction rounded DOWN to five
# points. Display their sum, not the hidden compensation as if it were a cost.
# The neutral province band is the live route: eastern/roman gates are retired.
HC_NATIVE = {
 'global_missionary_strength': Decimal('0.02'),
 'church_influence_modifier': Decimal('0.10'),
 'local_unrest': Decimal('-3'),
 'local_manpower_modifier': Decimal('0.33'),
}
hc_modifiers=(ROOT/'common/event_modifiers/RIP_church_redesign_modifiers.txt').read_text(encoding='utf-8-sig')
def hc_modifier_values(name):
 body=re.search(r'(?m)^'+re.escape(name)+r'\s*=\s*\{([^{}]*)\}',hc_modifiers)[1]
 return {key:Decimal(value) for key,value in re.findall(r'(\w+)\s*=\s*(-?[\d.]+)',body)}
def hc_display(value,percent=False,inverse=False):
 value=value*(100 if percent else 1)
 number=format(value.quantize(Decimal('0.001')),'f').rstrip('0').rstrip('.') or '0'
 if number=='-0': number='0'
 if value>0: number='+'+number
 colour='§W' if not value else ('§G' if (value<0 if inverse else value>0) else '§R')
 return colour+number+('%' if percent else '')+'§!'
HC_SPENDING=('§YSpend capacity§!\\n'
 'Icon: §Y7 HC§! · §Y5 years§!\\n'
 'Synod: §Y7 HC + 75 / 100 ducats§! · §Y10 years§!\\n'
 'Parish visit: §Y2 HC + 100 ducats + 25 ADM§! · §Y10 years§!')
hc_tooltip_rows=[]
for value in range(100,-1,-1):
 fraction=Decimal(value)/100
 band=value//5
 correction=hc_modifier_values('rip_church_gc_pa_country_'+str(band))
 correction.update(hc_modifier_values('rip_church_gc_middle_pa_local_'+str(band)))
 net={key:base*fraction+correction[key] for key,base in HC_NATIVE.items()}
 label=('§YHierarchical Capacity: '+str(value)+'%§!\\n'
  'Capacity of the local Greek Catholic hierarchy, separate from Rome.\\n\\n'
  '§YRecurring gain from the state religion§!\\n'
  '§G+2.5 HC per year (about +0.208 per month)§!\\n'
  'Country modifiers affect growth. Events, decisions and missions can change HC.\\n\\n'
  '§YNet effects at this value§!\\n'
  'Country missionary strength: '+hc_display(net['global_missionary_strength'],percent=True)+'\\n'
  'Clergy influence: '+hc_display(net['church_influence_modifier'],percent=True)+'\\n'
  'Owned Greek Catholic province unrest: '+hc_display(net['local_unrest'],inverse=True)+'\\n'
  'Owned Greek Catholic province manpower: '+hc_display(net['local_manpower_modifier'],percent=True)+'\\n'
  '§gWhole capacity points shown. Province effects apply to owned Greek Catholic provinces.§!\\n\\n'
  +HC_SPENDING)
 hc_tooltip_rows.append((f'patriarch_authority = {value/100:.2f}',label))
# Every leaf is literal: nested variable/custom-text returns are reparsed by
# the custom GUI and previously rendered raw property keys in the hover text.
ui_readout('GetChurchCapacityTooltip',hc_tooltip_rows)
for key,value in list(DATA.items()):
 if (key.startswith(('rip_church_gc_', 'rip_church_readout_getchurchdevotional', 'rip_church_gui_shared_status'))
     or key in ('greek_catholic_religion_desc','rip_church.6.d','rip_church_gui_synod_tt')):
  DATA[key]=re.sub(r'\bPA\b','HC',value.replace('Patriarchal Authority','Hierarchical Capacity').replace('Patriarch Authority','Hierarchical Capacity'))
DATA['rip_church_gc_resources']='Hierarchical Capacity: [Root.GetChurchAuthorityReadout]'
DATA['rip_church_gui_synod_active']='Active: [Root.GetChurchLocalInstitution]'
DATA['rip_church_gui_synod_active_tt']='Use the Synod button in this card to choose the local institution. Opening the menu is free, and an enactment uses the single synod slot for ten years.\\nInfrastructure costs 7 HC and 75 ducats. Coexistence costs 7 HC and 100 ducats and requires a protected community. An active institution cannot be replaced.'
DATA['rip_church_gc_native_privileges_button_tt']=DATA['rip_church_gui_synod_active_tt']
DATA['rip_church_rite_badge_yes']='§GCommunity rights guaranteed§!'
DATA['rip_church_rite_badge_no']='§YCommunity rights not guaranteed§!'
DATA['rip_church_rite_effects_offer']='Cost: §Y1 ADM§! per development\\nUnrest §G-2.5§! · tax §R-15%§! · manpower §R-20%§!\\nAt least 10 years; the faith is unchanged'
DATA['rip_church_rite_effects_active']='Unrest §G-2.5§! · tax §R-15%§! · manpower §R-20%§!\\nRevoke after 10 years: §R+3 unrest§! for 10 years\\nThe faith is unchanged'
DATA['rip_church_rite_effects_ecumenical']='Ecumenical: unrest §G-3§! · tax §R-10%§! · manpower §R-15%§!\\nRevoke after 10 years: §R+3 unrest§! for 10 years\\nThe faith is unchanged'
DATA['rip_church_rite_effects_title']='Effect on the province'
DATA['rip_church_rite_effects_title_tt']='$rip_church_rite_help_tt$'
DATA['rip_church_rite_effects']='[Root.GetChurchRiteEffects]'
DATA['rip_church_rite_effects_tt']='$rip_church_rite_help_tt$'
DATA['rip_church_rite_note']='Provincial charter: distinct from exact canonical parish status or voluntary assent to the Union.'
DATA['rip_church_rite_note_tt']='$rip_church_rite_help_tt$'
DATA['rip_church_gc_controller_readout']='Curia controller\\n§Y[Root.GetChurchCuriaController]§!'
DATA['rip_church_gc_curia_note']='Papal State\\nOpinion of us:\\n[Root.GetChurchPapalOpinion]'
DATA['rip_church_gc_curia_note_tt']='The Catholic Papal State is our diplomatic contact in Rome. Papal opinion and communion with Rome grant no cardinalship, Curia vote, conclave seat or electoral voice.'
DATA['rip_church_gui_slot_free']='Synod slot\\n§Y0 / 1§!'
DATA['rip_church_gui_slot_used']='Synod slot\\n§G1 / 1§!'
DATA['rip_church_gc_holy_see_gift_state']='[Root.GetChurchGiftReason]'
DATA['rip_church_gc_deputation_button']='Send a deputation'
DATA['rip_church_gc_holy_see_gift_state_tt']=DATA['rip_church_gc_holy_see_gift_button_tt']
DATA['rip_church_gc_controller_readout_tt']='Country currently controlling the Catholic Curia: [Root.GetChurchCuriaController]. This is not the birthplace or nationality of the Pope. Reopening the Curia tab refreshes the current controller.'
for key in ('rip_church_gc_resources_tt','rip_church_gc_help_tt'):
 DATA[key]=GC_CAPACITY_HELP
DATA['rip_church_gc_capacity_hover_tt']='[Root.GetChurchCapacityTooltip]'
DATA['rip_church_authority_heading_tt']='[Root.GetChurchAuthorityTooltip]'
DATA['rip_church_native_authority_tooltip']='$PATRIARCH_DESCRIPTION$'
DATA['rip_church_ro_authority_communion_tt']=(
 '§YPatriarchal Authority§! remains the native 0–100 measure of this hierarchy, not a schism meter.\\n'
 '§YWhile communion with the Eastern churches remains unbroken§!, each owned Orthodox parish receives §G+5 local tolerance of heretics§! and its local religious-unity weight is removed.\\n'
 'During a listed coercive church policy, protection falls to §G+3 local tolerance§! and half the religious-unity weight is removed. An external schism withdraws these guarantees, and reconciliation restores them. '
 'These are local safeguards only: provinces keep their faith and are never converted automatically.')
DATA['rip_church_ro_authority_schism_tt']=(
 '§YPatriarchal Authority§! remains the native 0–100 measure of this hierarchy, not a schism meter.\\n'
 'The state has deliberately broken communion with the Eastern churches, so Orthodox parishes no longer receive the communion-based tolerance or religious-unity protections. '
 'Reconciliation can restore those local guarantees. Province religions do not change automatically.')
DATA['rip_church_orthodox_authority_jurisdiction_tt']=(
 '§YPatriarchal Authority§! is the native measure of the Orthodox hierarchy. The local metropolitanate changes jurisdiction only: state and provinces remain Orthodox and in communion. '
 'A separate confession requires a deliberate later break; this authority bar never converts provinces.')
custom+=defined('GetChurchAuthorityTooltip',[
 (f'religion = greek_catholic {gate}',f'rip_church_readout_getchurchcapacitytooltip_{i}')
 for i,(gate,_) in enumerate(hc_tooltip_rows)
 ]+[
    ('religion = russian_orthodox has_country_flag = rip_church_ro_schismatic','rip_church_ro_authority_schism_tt'),
    ('religion = russian_orthodox','rip_church_ro_authority_communion_tt'),
    ('religion = orthodox has_country_flag = rip_ro_stage_autocephaly','rip_church_orthodox_authority_jurisdiction_tt'),
    ('always = yes','rip_church_native_authority_tooltip')])
DATA['greek_catholic_religion_desc']+=' The Hierarchical Capacity bar in the religion window lists what it pays for.'
DATA['rip_church_authority_heading']='[Root.GetChurchAuthorityHeading]'
DATA['rip_church_gc_capacity_heading']='Hierarchical Capacity'
DATA['rip_church_native_authority_heading']='Patriarch Authority'
custom+=defined('GetChurchAuthorityHeading',[
 ('religion = greek_catholic','rip_church_gc_capacity_heading'),
 ('always = yes','rip_church_native_authority_heading')])
# Community-rights counts (status card). Literal leaves only: the custom GUI rejects a
# nested [Root.var.GetValue] returned from defined_text, and a direct GetValue on a
# variable that was never set (a country converted since the last monthly refresh)
# prints nothing and logs "Unknown text property" every frame. check_variable reads an
# unset variable as 0, so these rows always return a number, never an empty string.
COUNT_CAP=100
for family in ('Eastern','Latin'):
 variable='rip_church_gui_'+family.lower()+'_parishes'
 ui_readout('GetChurch'+family+'Count',
  [(f'check_variable = {{ which = {variable} value = {n} }}',f'§Y{n}+§!' if n==COUNT_CAP else f'§Y{n}§!')
   for n in range(COUNT_CAP,0,-1)]+[('always = yes','§g0§!')])
for key in ('rip_church_gui_count_eastern','rip_church_gui_count_eastern_tt','rip_church_gui_count_eastern_value','rip_church_gui_count_eastern_value_tt',
            'rip_church_gui_count_latin','rip_church_gui_count_latin_tt','rip_church_gui_count_latin_value','rip_church_gui_count_latin_value_tt',
            'rip_church_gui_parish_counts','rip_church_gui_parish_counts_tt','rip_church_gui_zero_count',
            'rip_church_gui_eastern_count_value','rip_church_gui_latin_count_value'):
 DATA.pop(key,None)
DATA['rip_church_gui_count_value']='Rights guaranteed · Orthodox: [Root.GetChurchEasternCount] · Catholic: [Root.GetChurchLatinCount]'
DATA['rip_church_gui_count_value_tt']=('§WCommunity rights guaranteed§!\\n'
 '§YOrthodox§!: our provinces of Orthodox or Muscovite Orthodox faith where we guarantee community rights.\\n'
 '§YCatholic§!: our provinces of Catholic faith where we guarantee community rights.\\n'
 'Provinces without a guarantee are not counted. To add one, select a controlled city and press Guarantee community rights in its province panel.\\n'
 'The ecumenical settlement needs one Orthodox guarantee (Muscovite Orthodox does not count) and one Catholic guarantee; a compact of coexistence needs one of any of the three faiths.\\n'
 'Updated monthly and whenever rights change.\\n'
 '§gProvincial charters record royal protection rather than exact canonical parish rolls or voluntary assent to the Union.§!')
# The authority label over the native bar, and the status the funded network leaves on the country.
DATA['rip_church_reconcile_button']='Reconcile'
DATA['rip_church_ro_authority_label']='Patriarch Authority'
DATA['rip_church_ro_authority_label_tt']=DATA['rip_church_authority_heading_tt']
# Compact panel readouts: the GUI generator no longer uses the old three-step
# tutorial or the split tile captions. Keep every live widget localized.
DATA.update({
 'rip_church_ro_fuel':'Fervor\\n[Root.GetChurchROFervor] / 100',
 'rip_church_ro_slots':'Policies\\n[Root.GetChurchROPolicies] / [Root.GetChurchROCapacity]',
 'rip_church_ro_network':'Nodes\\n[Root.GetChurchRONodes] / [Root.GetChurchRONodeLimit]',
 'rip_church_ro_authority_link':'Monthly Fervor: [Root.GetChurchRONet]',
 'rip_church_ro_fuel_tt':RO_TILE_TT['fervor'],
 'rip_church_ro_slots_tt':RO_TILE_TT['policies'],
 'rip_church_ro_network_tt':RO_TILE_TT['nodes'],
 'rip_church_ro_authority_link_tt':RO_TILE_TT['fervor'],
 'rip_church_ro_action_active':'§GActive§!',
})
for key in ('war','mercy','building','mission'):
 DATA['rip_church_icon_'+key+'_state']='[Root.GetChurchIcon'+key.title()+'Action]'
DATA['rip_ro_funded_trade_missions']='Funded trade missions'
DATA['desc_rip_ro_funded_trade_missions']='An active missionary network. Each funded node pays 3 Fervor a month and adds trade power and missionary strength in your parishes there. Conversion operates through eligible trade-node policies; this status grants no additional national bonus.'
DATA['rip_ro_holy_cities_close_tt']='Close the register.'
outputs.update(split_custom_localization(custom, 'church'))
DATA['rip_church_gui_ecumenism_state_tt']=DATA['rip_church_gui_ecumenism_tt']
for key in ('cost','peace','rome','cooldown','history'):
 DATA['rip_church_gui_contact_'+key+'_tt']=DATA['rip_church_gc_deputation_button_tt']
for key,value in list(DATA.items()):
 if key.startswith(('rip_church_gui_','rip_church_gc_')) and not key.endswith('_tt'):
  DATA.setdefault(key+'_tt',value)
# ---- UX copy pass: titles uppercase, no tooltip that repeats its label, reasons say what to do.
UX_COPY={
 'rip_church_gui_shared_status': 'Papal opinion: [Root.GetChurchPapalOpinion] · Hierarchical Capacity: [Root.GetChurchAuthorityReadout]',
 'rip_church_gui_shared_status_tt': '§YPapal opinion§!: how the Papal State regards us, as of your last visit to the Curia tab. Gifts and deputations raise it.\\n§YHierarchical Capacity§!: the strength of our Eastern hierarchy, shown in the religion window. It pays for icons, synods and parish visits.',
 'rip_church_gui_communion_cell_tt': "We keep the Byzantine rite and our own bishops while in communion with Rome. Rome's opinion of us is separate (Curia tab).",
 'rip_church_gui_rite_cell_tt': "A guarantee protects a province's rite and clergy under Greek Catholic rule. It does not convert the province or bring it into the Union. Guarantee rights from the province panel.",
 'rip_church_gui_institutions_title': 'SYNOD AND ECUMENISM',
 'rip_church_gui_slot_free': 'Synod slot\\n§GFree§!',
 'rip_church_gui_slot_used': 'Synod slot\\n§YIn use§!',
 'rip_church_gui_slot_state_tt': 'One synod institution at a time, lasting 10 years. Opening the menu is free.',
 'rip_church_gui_synod_active_tt': 'The institution now in force. It lasts 10 years and cannot be replaced early.',
 'rip_church_gc_native_privileges_button': 'Convene a synod',
 'rip_church_gc_native_privileges_button_tt': 'Choose an institution for our hierarchy. Opening the menu is free, and enacting one lasts 10 years.\\n§YEastern foundations§!: §Y7 HC§! and §Y75 ducats§!\\n§YCoexistence§!: §Y7 HC§! and §Y100 ducats§!, needs a province with guaranteed rights',
 'rip_church_gui_policy_done': '§GConcluded§!',
 'rip_church_gui_ecumenism': 'Conclude settlement',
 'rip_church_readout_getchurchecumenismreason_0': '§GSettlement concluded§!',
 'rip_church_readout_getchurchecumenismreason_2': '§RRequires 20 years in the Union§!',
 'rip_church_readout_getchurchecumenismreason_3': '§RWait 10 years after forced integration§!',
 'rip_church_readout_getchurchecumenismreason_6': '§RGuarantee rights in an Orthodox province§!',
 'rip_church_readout_getchurchecumenismreason_7': '§RGuarantee rights in a Catholic province§!',
 'rip_church_readout_getchurchecumenismreason_8': '§RAn Orthodox ally needs +100 opinion of us§!',
 'rip_church_readout_getchurchecumenismreason_9': '§GReady to conclude§!',
 'rip_church_gui_ecumenism_tt': '§YEcumenical settlement§!\\nA limited diplomatic and local administrative settlement between Orthodox and Catholic communities, not a restoration of full ecclesial communion.\\n§YRequires§!\\n20 years in the Union, no forced integration for 10 years, stability +2 and peace.\\nGuaranteed rights in an Orthodox and in a Catholic province.\\nAn Orthodox ally with +100 opinion of us (Muscovite Orthodox does not count).\\n§YEffect§!\\n§Gunrest -3§!, §Rtax -10%§!, §Rlevies -15%§! in every guaranteed province.\\nOrthodox and Catholic states gain +15 mutual opinion as diplomatic goodwill only. Russian Orthodox states are excluded.\\nCosts nothing and is never withdrawn.',
 'rip_church_gc_icons_title': 'DEVOTIONAL ICONS',
 'rip_church_gc_icons_note': '§Y7 HC§! each · lasts §Y5 years§! · one at a time',
 'rip_church_gc_icons_note_tt': 'An icon cannot be cancelled or replaced until it ends. Hover an icon for its effects.',
 'rip_church_readout_getchurchdevotionalliturgy_1': 'Liturgy\\n§ROne at a time§!',
 'rip_church_readout_getchurchdevotionalliturgy_3': 'Liturgy\\n§GAvailable§!',
 'rip_church_readout_getchurchdevotionallearning_1': 'Learning\\n§ROne at a time§!',
 'rip_church_readout_getchurchdevotionallearning_3': 'Learning\\n§GAvailable§!',
 'rip_church_readout_getchurchdevotionalcharity_1': 'Almsgiving\\n§ROne at a time§!',
 'rip_church_readout_getchurchdevotionalcharity_3': 'Almsgiving\\n§GAvailable§!',
 'rip_church_gc_icon_liturgy_button_tt': '§YIcon of the Divine Liturgy§!\\n§G+1 yearly prestige§! · §G+1 diplomatic reputation§! · §G+20% improve relations§!\\nCosts §Y7 HC§! · lasts §Y5 years§!. One icon at a time; it cannot be cancelled.',
 'rip_church_gc_icon_learning_button_tt': '§YIcon of Eastern Learning§!\\n§G-5% development cost§! · §G-5% technology cost§!\\nCosts §Y7 HC§! · lasts §Y5 years§!. One icon at a time; it cannot be cancelled.',
 'rip_church_gc_icon_charity_button_tt': '§YIcon of Almsgiving§!\\n§G-1 national unrest§! · §G-10% stability cost§!\\nCosts §Y7 HC§! · lasts §Y5 years§!. One icon at a time; it cannot be cancelled.',
 'rip_church_gc_curia_note': 'Papal State\\nOpinion: [Root.GetChurchPapalOpinion]',
 'rip_church_gc_curia_note_tt': 'How the Papal State regards us. Gifts and deputations raise it. Papal opinion and communion with Rome grant no cardinalship, Curia vote, conclave seat or electoral voice.',
 'rip_church_gc_controller_shield_tt': 'The country that won the last papal election and controls the Curia. Click to open its country view.',
 'rip_church_gc_controller_readout_tt': "The country that controls the Catholic Curia, not the Pope's homeland. Reopen this tab to refresh.",
 'rip_church_gc_deputation_button_tt': 'Costs §Y50 ducats§! and grants +25 opinion in both directions, decaying by 2 per year.\\nOnce every 5 years, at peace, with a Catholic Papal State. No votes or cardinals.',
 'rip_church_gui_contact_cost': '§Y50 ducats§! · §G+25 opinion both ways§! · once per 5 years',
 'rip_church_gc_holy_see_gift_summary': '§Y100 ducats§! · §G+25 Papal opinion§! · once per 5 years',
 'rip_church_gc_holy_see_gift_button_tt': 'Costs §Y100 ducats§!. The Papal State gains +25 opinion of us, decaying by 5 per year.\\nOnce every 5 years, at peace, with a Catholic Papal State. Goodwill only: no votes or cardinals.',
 'rip_church_readout_getchurchmissionreason_1': '§RRequires a Catholic Papal State§!',
 'rip_church_readout_getchurchmissionreason_5': '§RAvailable again in under 1 year§!',
 'rip_church_readout_getchurchmissionreason_6': '§RAvailable again in 1-2 years§!',
 'rip_church_readout_getchurchmissionreason_7': '§RAvailable again in 2-3 years§!',
 'rip_church_readout_getchurchmissionreason_8': '§RAvailable again in 3-4 years§!',
 'rip_church_readout_getchurchmissionreason_9': '§RAvailable again in 4-5 years§!',
 'rip_church_readout_getchurchgiftreason_1': '§RRequires a Catholic Papal State§!',
 'rip_church_readout_getchurchgiftreason_5': '§RAvailable again in under 1 year§!',
 'rip_church_readout_getchurchgiftreason_6': '§RAvailable again in 1-2 years§!',
 'rip_church_readout_getchurchgiftreason_7': '§RAvailable again in 2-3 years§!',
 'rip_church_readout_getchurchgiftreason_8': '§RAvailable again in 3-4 years§!',
 'rip_church_readout_getchurchgiftreason_9': '§RAvailable again in 4-5 years§!',
 'rip_church_gc_union_tab_union_tt': 'Status, synod, ecumenism and devotional icons.',
 'rip_church_gc_curia_tab_union_tt': 'Diplomatic contact with the Papal State: deputations and gifts.',
 'rip_church_gc_union_tab_curia_tt': 'Status, synod, ecumenism and devotional icons.',
 'rip_church_gc_curia_tab_curia_tt': 'Diplomatic contact with the Papal State: deputations and gifts.',
 'rip_church_rite_heading_tt': 'Guarantee the rite and clergy of an Orthodox or Catholic community under Greek Catholic rule. The province keeps its faith and does not join the Union.\\n§gA provincial charter of protection, distinct from exact canonical parish status or voluntary assent to the Union.§!',
 'rip_church_rite_badge_yes': '§GRights guaranteed§!',
 'rip_church_rite_badge_no': '§YRights not guaranteed§!',
 'rip_church_rite_recognized': 'Rights are guaranteed in this province: the community keeps its rite and clergy under Greek Catholic rule.',
 'rip_church_rite_unrecognized': 'No guarantee here yet. Guaranteeing rights protects the local rite and clergy.',
 'rip_church_rite_effects_title': 'EFFECTS ON THE PROVINCE',
 'rip_church_rite_effects_offer': 'Costs §Y1 ADM§! per development\\nUnrest §G-2.5§! · tax §R-15%§! · manpower §R-20%§!\\nCannot be revoked for 10 years',
 'rip_church_rite_effects_offer_ecumenical': 'Costs §Y1 ADM§! per development\\nUnrest §G-3§! · tax §R-10%§! · manpower §R-15%§!\\nCannot be revoked for 10 years',
 'rip_church_rite_effects_active': 'Unrest §G-2.5§! · tax §R-15%§! · manpower §R-20%§!\\nCannot be revoked yet (10-year minimum)\\nRevoking later: §R+3 unrest§! for 10 years',
 'rip_church_rite_effects_active_open': 'Unrest §G-2.5§! · tax §R-15%§! · manpower §R-20%§!\\nMay be revoked now\\nRevoking: §R+3 unrest§! for 10 years',
 'rip_church_rite_effects_ecumenical': 'Unrest §G-3§! · tax §R-10%§! · manpower §R-15%§!\\nCannot be revoked yet (10-year minimum)\\nRevoking later: §R+3 unrest§! for 10 years',
 'rip_church_rite_effects_ecumenical_open': 'Unrest §G-3§! · tax §R-10%§! · manpower §R-15%§!\\nMay be revoked now\\nRevoking: §R+3 unrest§! for 10 years',
 'rip_church_rite_effects_tt': 'While the guarantee stands, Union backlash and Muscovite missions skip this province. It lapses if the owner leaves the Union or the province changes faith.',
 'rip_church_rite_note_tt': 'While the guarantee stands, Union backlash and Muscovite missions skip this province. It lapses if the owner leaves the Union or the province changes faith.',
 'rip_church_rite_note': 'The province keeps its faith; it is not converted and does not join the Union.',
 'rip_church_recognize_rite_button_tt': 'Costs §Y1 ADM§! per development. Local unrest falls by 2.5, local tax falls by 15% and manpower by 20%; after the ecumenical settlement, unrest -3, tax -10% and manpower -15%.\\nThe province is not converted and does not enter the Union. It is spared Union backlash and Muscovite missions. The guarantee cannot be revoked for 10 years.',
 'rip_church_revoke_rite_button_tt': 'Possible after 10 years. No refund: the province gains §R+3 unrest§! for 10 years.\\nRevoking counts as forced integration: for 10 years our Orthodox provinces without a guarantee risk unrest and rebels, and the ecumenical settlement is barred.',
 'desc_rip_church_rite': "Our Greek Catholic government guarantees this community's rite and clergy by charter. The province keeps its faith; it is not converted and does not enter the Union. Binding for at least 10 years.\\nDistinct from exact canonical parish status or voluntary assent to the Union. The tax and manpower reductions reflect the crown's administrative compromise in protecting local arrangements and autonomy, not a penalty upon another faith.",
 'rip_church_rite_panel_show_button': 'Show community rights',
 'rip_church_rite_panel_show_button_tt': 'Show the Community Rights panel for this province again.',
 'rip_church_rite_panel_hide_button_tt': 'Hide this panel. The Community Rights button in the state window shows it again.',
 'rip_church_gc_window_toggle_tt': 'Show or hide the Union of the Churches window.',
 'rip_church.6.d': 'The local synod sits under the Uniate metropolitan to settle the institutions of our eparchies. While communion with Rome stands in diplomacy, the Eastern hierarchy orders its schools, parishes, and charters of coexistence at home.',
 'rip_church_gc_infrastructure_button_tt': 'The local synod\'s foundations institution costs §Y7 HC§! and §Y75 ducats§! and lasts §Y10 years§! (occupies the single synod slot).',
 'rip_church_gc_coexistence_button_tt': 'The local synod\'s coexistence compact costs §Y7 HC§! and §Y100 ducats§!, requires a province with guaranteed community rights, and lasts §Y10 years§! (occupies the single synod slot).',
}
DATA.update(UX_COPY)
# These lists mirror the action triggers; opening the synod itself remains free.
CHECKLISTS = {
 'ecumenism': [('Faith','Greek Catholic'),('SettlementOpen','Settlement not yet concluded'),('UnionYears','20 years in the Union'),('Integration','10 years without forced integration'),('Stability','Stability +2'),('Peace','Peace'),('OrthodoxRights','Orthodox community rights'),('CatholicRights','Catholic community rights'),('OrthodoxAlly','Orthodox ally: +100 opinion')],
 'icon': [('Faith','Greek Catholic'),('Capacity','7 HC'),('IconFree','No active icon')],
 'synod': [('Faith','Greek Catholic'),('Peace','Peace to enact'),('SynodFree','Synod slot free'),('Capacity','7 HC'),('Treasury75','75 ducats: foundations'),('Treasury100','100 ducats: coexistence'),('SynodCommunity','Controlled community with guaranteed rights: coexistence')],
 'deputation': [('Faith','Greek Catholic'),('Peace','Peace'),('Rome','Catholic Papal State'),('Treasury50','50 ducats'),('DeputationCooldown','Five-year cooldown')],
 'gift': [('Faith','Greek Catholic'),('Peace','Peace'),('Rome','Catholic Papal State'),('Treasury100','100 ducats'),('GiftCooldown','Five-year cooldown')],
}
CHECKLIST_TARGETS = {
 'ecumenism': ('rip_church_gui_ecumenism_tt','rip_church_gui_ecumenism_reason_tt','rip_church_gui_ecumenism_state_tt'),
 'icon': tuple('rip_church_gc_icon_'+key+'_'+kind+'_tt' for key in ('liturgy','learning','charity') for kind in ('button','state')),
 'synod': ('rip_church_gc_native_privileges_button_tt',),
 'deputation': ('rip_church_gc_deputation_button_tt',)+tuple('rip_church_gui_contact_'+key+'_tt' for key in ('cost','peace','rome','cooldown','history')),
 'gift': ('rip_church_gc_holy_see_gift_button_tt','rip_church_gc_holy_see_gift_state_tt','rip_church_gc_holy_see_gift_summary_tt'),
}
CHECKLIST_LABELS = {
 'french': ('Conditions actuelles', 'Foi grecque-catholique', "20 ans dans l'Union", '10 ans sans intégration forcée', 'Stabilité +2', 'Paix', 'Droits orthodoxes garantis', 'Droits catholiques garantis', 'Allié orthodoxe : opinion +100', '7 HC', "Aucune icône active", 'Place au synode libre', '50 ducats', '75 ducats : fondations', '100 ducats : coexistence', 'Communauté contrôlée aux droits garantis : coexistence', 'État pontifical catholique', 'Délai de cinq ans'),
 'german': ('Aktuelle Voraussetzungen', 'Griechisch-katholisch', '20 Jahre in der Union', '10 Jahre ohne Zwangseingliederung', 'Stabilität +2', 'Frieden', 'Orthodoxe Rechte garantiert', 'Katholische Rechte garantiert', 'Orthodoxer Verbündeter: Meinung +100', '7 HC', 'Keine aktive Ikone', 'Synodenplatz frei', '50 Dukaten', '75 Dukaten: Grundlagen', '100 Dukaten: Koexistenz', 'Kontrollierte Gemeinschaft mit garantierten Rechten: Koexistenz', 'Katholischer Kirchenstaat', 'Fünfjährige Wartezeit'),
 'spanish': ('Requisitos actuales', 'Fe greco-católica', '20 años en la Unión', '10 años sin integración forzada', 'Estabilidad +2', 'Paz', 'Derechos ortodoxos garantizados', 'Derechos católicos garantizados', 'Aliado ortodoxo: opinión +100', '7 HC', 'Ningún icono activo', 'Puesto sinodal libre', '50 ducados', '75 ducados: fundamentos', '100 ducados: coexistencia', 'Comunidad controlada con derechos garantizados: coexistencia', 'Estado Pontificio católico', 'Espera de cinco años'),
}
CHECKLIST_LABEL_KEYS = ('Faith','UnionYears','Integration','Stability','Peace','OrthodoxRights','CatholicRights','OrthodoxAlly','Capacity','IconFree','SynodFree','Treasury50','Treasury75','Treasury100','SynodCommunity','Rome','DeputationCooldown')
# derived tooltips that were copied from keys changed above, before this block ran
for key in ('liturgy','learning','charity'):
    DATA['rip_church_gc_icon_'+key+'_state_tt']=DATA['rip_church_gc_icon_'+key+'_button_tt']
DATA['rip_church_gc_holy_see_gift_state_tt']=DATA['rip_church_gc_holy_see_gift_button_tt']
DATA['rip_church_gc_holy_see_gift_summary_tt']=DATA['rip_church_gc_holy_see_gift_button_tt']
for key in ('cost','peace','rome','cooldown','history'):
    DATA['rip_church_gui_contact_'+key+'_tt']=DATA['rip_church_gc_deputation_button_tt']
DATA['rip_church_gui_ecumenism_state_tt']=DATA['rip_church_gui_ecumenism_tt']
DATA['rip_church_gui_ecumenism_reason_tt']='[Root.GetChurchEcumenismReason]\\n'+DATA['rip_church_gui_ecumenism_tt']
# tooltips whose binding the GUI generator no longer emits (tooltip=False): drop the keys too
for key in ('rip_church_gc_heading_tt','rip_church_gui_status_title_tt','rip_church_gui_institutions_title_tt',
            'rip_church_gc_icons_title_tt','rip_church_gc_curia_heading_tt','rip_church_gc_contact_title_tt',
            'rip_church_rite_effects_title_tt','rip_church_gc_capacity_heading_tt'):
    DATA.pop(key,None)
from ro_history_localisation import COPY as RO_HISTORY_COPY
DATA.update(RO_HISTORY_COPY)
from old_believer_localisation import COPY as OLD_BELIEVER_COPY
assert not (set(OLD_BELIEVER_COPY) & set(RO_HISTORY_COPY)), 'Old Believer copy must not override historical keys'
from church_governance_localisation import COPY as GOVERNANCE_COPY
DATA.update(OLD_BELIEVER_COPY)
DATA.update(GOVERNANCE_COPY)
# These historical keys now have one generator-owned definition. Retire the
# former hand-maintained copies, preserving every unrelated key and the BOM.
legacy_ro_paths = ['localisation/RIP_MOS_RUS_realm_l_english.yml'] + [
 f'localisation/replace/RIP_MOS_RUS_content_l_{lang}.yml'
 for lang in ('french','german','spanish')
 if (ROOT / f'localisation/replace/RIP_MOS_RUS_content_l_{lang}.yml').is_file()]
for legacy_path in legacy_ro_paths:
 source = (ROOT/legacy_path).read_text(encoding='utf-8')
 rows = []
 for row in source.splitlines(keepends=True):
  match = re.match(r'\s*([^\s:]+):\d+\s',row)
  if not match or match[1] not in RO_HISTORY_COPY:
   rows.append(row if row.strip() else '\n')
 outputs[legacy_path] = ''.join(rows)
union_labels = {'english': 'Union', 'french': 'Union', 'german': 'Union', 'spanish': 'Unión'}
authority_labels = {
    'english': 'Patriarch Authority',
    'french': 'Autorité patriarcale',
    'german': 'Patriarchale Autorität',
    'spanish': 'Autoridad patriarcal',
}
for lang in ('english','french','german','spanish'):
    language_data = dict(DATA)
    language_data['current_patriarch_authority_text'] = authority_labels[lang]
    language_data['rip_church_gc_window_toggle'] = union_labels[lang]
    rows = '\ufeffl_'+lang+':\n'+''.join(f' {k}:0 "{v.replace(chr(34),chr(39))}"\n' for k,v in sorted(language_data.items()))
    rows = render_localisation(lang, rows)
    translations = dict(zip(CHECKLIST_LABEL_KEYS, CHECKLIST_LABELS.get(lang, ())[1:]))
    translations['GiftCooldown'] = translations.get('DeputationCooldown', 'Five-year cooldown')
    translations['SettlementOpen'] = {'french': 'Accord non encore conclu', 'german': 'Einigung noch nicht geschlossen', 'spanish': 'Acuerdo aún no concluido'}.get(lang, 'Settlement not yet concluded')
    heading = CHECKLIST_LABELS[lang][0] if lang in CHECKLIST_LABELS else 'Current requirements'
    for checklist,keys in CHECKLIST_TARGETS.items():
        suffix='\\n\\n§Y'+heading+'§!'+''.join('\\n'+translations.get(name,label)+': [Root.GetChurchCheck'+name+']' for name,label in CHECKLISTS[checklist])
        for key in keys:
            pattern = re.compile(r'(?m)^( '+re.escape(key)+r':0 ")([^"\r\n]*)(")$')
            rows, count = pattern.subn(lambda match: match[1]+match[2]+suffix+match[3], rows)
            if count != 1:
                raise ValueError(f'{lang}: expected one tooltip {key}, found {count}')
    if lang != 'english':
        met, missing = {'french': ('Rempli','Manquant'), 'german': ('Erfüllt','Fehlt'), 'spanish': ('Cumplido','Falta')}[lang]
        rows = rows.replace('rip_church_requirement_met:0 "£yes£ §GMet§!"', 'rip_church_requirement_met:0 "£yes£ §G'+met+'§!"')
        rows = rows.replace('rip_church_requirement_missing:0 "£no£ §RMissing§!"', 'rip_church_requirement_missing:0 "£no£ §R'+missing+'§!"')
    outputs[f'localisation/replace/RIP_shared_church_redesign_l_{lang}.yml'] = rows
# Regression guard: the province action is a guarantee of community rights, never the
# recognition of a parish or a rite. Patriarchate recognition (rip_church.3, ro_recognized)
# is a different mechanic and does not match.
old_framing=re.compile(r'\b(?:recogni[sz]e[sd]?|recognition of)\s+(?:the\s+|a\s+|an\s+)?(?:local\s+|eastern\s+|latin\s+|orthodox\s+)?(?:parish|parishes|rite|rites)\b'
                       r'|\bconfessional autonomy\b|\brecogni[sz]ed\s+(?:\w+\s+)?(?:parish|parishes|rite|rites)\b',re.I)
bad=sorted(k for k,v in DATA.items() if old_framing.search(v))
if bad: raise SystemExit('Old recognition framing of the province action in: '+', '.join(bad))
stale=[]
for path,text in outputs.items():
    p=ROOT/path
    newline = '\n' if path.startswith('customizable_localization/') else '\r\n'
    # Compare without line endings: core.autocrlf checks these files out as CRLF,
    # which is not drift. Writing still uses the exact newline above.
    if not p.exists() or p.read_bytes().replace(b'\r\n',b'\n')!=text.replace('\r\n','\n').encode('utf-8'):
        stale.append(path)
        if not args.check:
            p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8',newline=newline)
print(('STALE' if args.check and stale else 'GENERATED')+f': {len(DATA)} keys; {len(stale)} files')
if args.check and stale: raise SystemExit(1)
