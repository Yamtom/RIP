"""English names for the Old Believer religion, rebels, communities and policy.

Emitted into localisation/replace/RIP_shared_church_redesign_l_*.yml by
tools/build_church_localisation.py, which refuses to start if a key here is
also owned by tools/ro_history_localisation.py: this file adds Old Believer
keys, it never overrides a Muscovite-history one.

The keys are read by common/religions/zzz_old_believer.txt,
common/rebel_types/old_believer.txt, events/RIP_shared_orthodox_OldBelievers.txt,
decisions/RIP_OldBelievers.txt and
common/event_modifiers/rip_old_believer_modifiers.txt. The three strings of the
console fixture live next to it, in tests/dev_tools/rip_ob_test_l_english.yml.

The Raskol disaster ends when the patriarch's authority falls below 60%, so the
policy texts say what each policy does to that pace and nothing about a timer.
"""
COPY = {
 'old_believer': 'Old Believer',
 'old_believer_religion_desc': 'The keepers of the old rite pray from the books their fathers used and refuse the revised service. Some receive visiting priests. Others entrust worship to lay elders. Their assemblies can endow refuges and shelter scattered congregations. A province follows the old rite where its adherents form the majority.',
 'old_believer_rebels_name': '$RELIGION$ Zealots',
 'old_believer_rebels_title': 'Old Believer Zealots',
 'old_believer_rebels_desc': 'These communities defend the old books. Their success can establish Old Believer majorities. A state conversion requires their faith to be dominant.',
 'old_believer_rebels_army': 'Old Believer Host',
 'old_believer_rebels_demand': 'Freedom for the Old Rite',
 'old_believer_rebels_demand_desc': 'Protect the Old Believers; if their faith is dominant, adopt it as the state confession.',
 'rip_ob.2.t': 'The Old Rite Takes Root',
 'rip_ob.2.d': 'An Old Believer community has grown for at least a decade. Acknowledge its majority, or maintain the mixed settlement through greater autonomy. Neither choice erases the community.',
 'rip_ob.2.a': 'Acknowledge the Old Believer majority',
 'rip_ob.2.b': 'Maintain a mixed settlement with greater autonomy',
 'rip_ob.3.t': 'Families of the Old Rite',
 'rip_ob.3.d': 'Families from a neighbouring Old Believer parish have established a minority here. The province keeps its religion.',
 'rip_ob.3.a': 'Record the community',
 'rip_ob_tolerate_title': 'Guarantee the Old Rite',
 'rip_ob_tolerate_desc': 'Extend royal protection to Old Believer congregations and grant modest tax concessions in exchange for quiet parishes. Toleration draws the Raskol closer to an end, while the communities endure beyond any turn of crown policy.',
 'rip_ob_repress_title': 'Enforce the Revised Books',
 'rip_ob_repress_desc': 'Dispatch church bailiffs and garrison officers to enforce the revised service books and close secret prayer houses. Hard enforcement prolongs the schism and breeds defiance and lost levies across Old Believer parishes.',
 'rip_ob_adopt_old_rite_title': 'Adopt the Old Believer Confession',
 'rip_ob_adopt_old_rite_desc': 'Proclaim the ancient pre-reform liturgy the confession of the throne itself once the capital and realm follow the old rite. The state leaves Muscovite patriarchal jurisdiction and places Old Believer congregations under royal protection without forcing provincial conversions.',
 'rip_ob_local_community': 'Old Believer Community',
 'desc_rip_ob_local_community': 'A persistent community, not necessarily a provincial majority. It survives conquest and the end of the Raskol.',
 'rip_ob_local_toleration': 'Old Rite Guaranteed',
 'desc_rip_ob_local_toleration': 'The current ruler guarantees the community in exchange for tax concessions.',
 'rip_ob_local_repression': 'Old Rite Persecuted',
 'desc_rip_ob_local_repression': 'Enforcement increases local unrest and reduces manpower.',
 'rip_ob_tolerant_policy': 'Toleration of the Old Rite',
 'desc_rip_ob_tolerant_policy': "Tolerance of heretics +1. Within the Muscovite jurisdiction, yearly patriarchal authority also falls by 0.5 percentage points; an Old Believer state has no common patriarchal-authority resource.",
 'rip_ob_repressive_policy': 'Enforcement of the Revised Books',
 'desc_rip_ob_repressive_policy': "Tolerance of heretics -1 and yearly patriarchal authority +0.5 percentage points. The communities keep their local penalties after the Raskol ends.",
}


# Three state institutions; generator-owned in all four fallback languages.
COPY.update({
 'rip_ob_choose_accord_title': 'Settle the Organization of the Old Rite',
 'rip_ob_choose_accord_desc': 'Current settlement: [Root.GetOldBelieverAccord].\\nDetermine whether Old Believer parishes receive fugitive priests from the established church or gather under their own lay elders and readers. The crown acts as patron to diverse settlements rather than founding a single church hierarchy.',
 'rip_ob_hold_assembly_title': 'Convene the Community Assembly',
 'rip_ob_hold_assembly_desc': 'Current mandate: [Root.GetOldBelieverMandate].\\nSummon delegates from the settlements to direct the common chest toward either manuscript scriptoria and schools or alms and mutual relief.',
 'rip_ob_endow_refuge_title': 'Endow a Refuge of the Old Rite',
 'rip_ob_endow_refuge_desc': 'Consider an endowment in one randomly chosen non-capital core where an existing Old Believer community seeks shelter. Once sealed, the foundation outlives borders and shifting rulers, though its privileges operate only while protected.',
 'rip_ob_institutions.1.t': 'Priests and Lay Elders',
 'rip_ob_institutions.1.d': 'The old books survive; an ordained priesthood is harder to keep. Some settlements receive priests who leave the reformed church, while others entrust preaching, marriage blessings, and reading to chosen lay elders. Neither path creates a new patriarchate.\\nCurrent settlement: [Root.GetOldBelieverAccord].',
 'rip_ob_institutions.1.a': 'Support visiting priests',
 'rip_ob_institutions.1.b': 'Entrust worship to lay elders',
 'rip_ob_institutions.2.t': 'The Community Assembly',
 'rip_ob_institutions.2.d': 'Delegates bring petitions from across the sketes and towns. The common chest can sustain scribes copying ancient service books and teaching young readers, or dispense alms and mutual relief when harvests fail.\\nCurrent mandate: [Root.GetOldBelieverMandate].',
 'rip_ob_institutions.2.a': 'Sustain manuscript schools',
 'rip_ob_institutions.2.b': 'Fund alms and mutual aid',
 'rip_ob_institutions.3.t': 'A Refuge for the Old Books',
 'rip_ob_institutions.3.d': 'The petitioners name [rip_ob_refuge_site.GetName], asking for a modest prayer house, workshops, and a protected charter. The parish keeps its present faith; granting the petition confirms an institution that outlives shifts of borders, though any hostile ruler may suspend its privileges.',
 'rip_ob_institutions.3.a': 'Endow the named refuge',
 'rip_ob_institutions.defer': 'Leave the matter open',
 'rip_ob_policy_cooldown_tt': 'The Old Believer policy can change once every §Y10 years§!.',
 'rip_ob_accord_terms_tt': 'Costs §Y75 ADM§! and §Y100 ducats§! on confirmation (plus §Y1 stability§! if changing an existing settlement); §Y20-year§! lock.',
 'rip_ob_assembly_terms_tt': 'Costs §Y50 ADM§! and §Y75 ducats§! on confirmation for a §Y10-year§! mandate; one mandate at a time.',
 'rip_ob_endow_refuge_terms_tt': 'Confirmation costs §Y50 DIP§!, §Y100 ducats§!, and §Y+10 local autonomy§! in the named province (fewer than 3 refuges; once every §Y10 years§!).',
 'rip_ob_institutions.1.a.tt': 'Confirms patronage of visiting priests for §Y75 ADM§! and §Y100 ducats§! (locked for §Y20 years§!).',
 'rip_ob_institutions.1.b.tt': 'Entrusts worship to lay elders for §Y75 ADM§! and §Y100 ducats§! (locked for §Y20 years§!).',
 'rip_ob_institutions.3.a.tt': 'Costs §Y100 ducats§! and §Y50 DIP§!; adds §Y+10 local autonomy§!. Grants §G-1§! local unrest, §G+15%§! local production efficiency, §R-15%§! local tax, and §R-1%§! missionary strength while protected.',
 'rip_ob_no_accord': 'No settlement chosen',
 'rip_ob_no_mandate': 'No current mandate',
 'rip_ob_priestly_accord': 'Patronage of Visiting Priests',
 'desc_rip_ob_priestly_accord': 'Communities receive clergy from outside the old-rite settlements. Missionary strength +1%, yearly prestige +0.5; tax income -5% pays for their support. This grants neither a patriarchate nor an independent episcopal succession.',
 'rip_ob_lay_accord': 'Worship under Lay Elders',
 'desc_rip_ob_lay_accord': 'Readers and lay elders direct communal worship and preserve the old books. Tolerance of the true faith +1 and idea cost -5%, at the cost of missionary strength -1%. Communities retain their diversity.',
 'rip_ob_manuscript_mandate': 'Manuscript Schools',
 'desc_rip_ob_manuscript_mandate': 'The community assembly supports readers, scribes and the study of old books. For 10 years: idea cost -5%, missionary strength -0.5%.',
 'rip_ob_mutual_aid_mandate': 'Communal Mutual Aid',
 'desc_rip_ob_mutual_aid_mandate': 'The assembly directs funds to alms and relief. For 10 years: national unrest -1, national tax -5%.',
 'rip_ob_active_refuge': 'Endowed Old Rite Refuge',
 'desc_rip_ob_active_refuge': 'An endowed prayer house and workshops sustain an existing Old Believer community. Local unrest -1, production efficiency +15%, tax -15%, missionary strength -1%. Benefits cease under repression or an unprotective conqueror; the community and foundation survive.',
 'rip_ob_inactive_refuge': 'Suspended Old Rite Endowment',
 'desc_rip_ob_inactive_refuge': 'The refuge foundation and its community survive, but its benefits are suspended. An Old Believer ruler or the toleration policy can reactivate them; repression overrides either form of protection.',
})
