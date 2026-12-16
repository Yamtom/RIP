"""Contracts for decision visibility, core requirements and KRU name resets."""
from itertools import combinations

from church_testlib import World, parse
from clausewitz_testlib import named_block, normalized, read


regional = read("decisions/PolesianBelarusianNations.txt")
for decision in ("polesian_nation", "polotsk_nation", "belarus_nation"):
    potential = normalized(named_block(named_block(regional, decision), "potential"))
    assert "NOT = { tag = KRU }" in potential, decision
    assert "NOT = { has_country_flag = rus_flag }" in potential, decision

polesia_potential = normalized(named_block(named_block(regional, "polesian_nation"), "potential"))
for major_tag in ("KIE", "UKR", "RUT", "VOL", "HLC", "VLN", "CHR", "PLT", "ZAZ", "HET", "SMO"):
    assert f"NOT = {{ tag = {major_tag} }}" in polesia_potential, major_tag
assert "tag = SMK" not in polesia_potential
assert "tag = TRV" in polesia_potential
assert "NOT = { government_rank = 2 }" in polesia_potential
assert "NOT = { num_of_cities = 10 }" in polesia_potential

belarus_potential = normalized(named_block(named_block(regional, "belarus_nation"), "potential"))
assert "OR = { tag = PLT tag = MSK tag = VTB tag = MSL }" in belarus_potential
assert "num_of_cities = 8" in belarus_potential
assert "OR = { ai = no AND = { ai = yes num_of_cities = 8 } }" not in belarus_potential

paths = read("decisions/KyivTriggers.txt")
for decision in ("rus_nation", "kyiv_factional_ruthenia", "kyiv_veche_republic", "kyiv_metropolitan_theocracy"):
    effect = named_block(named_block(paths, decision), "effect")
    assert effect.index("change_tag = KRU") < effect.index("on_change_tag_effect = yes") < effect.index("rip_kru_set_realm_name = yes")


class FormationWorld(World):
    def condition(self, key, value, scope, root, prev):
        if key == "owns_core_province":
            return value in scope["cores"]
        return super().condition(key, value, scope, root, prev)


def core_requirements(items):
    """The part of an allow block that decides which cores are needed."""
    kept = []
    for key, value in items:
        if key in ("owns_core_province", "dip", "limit"):
            kept.append((key, value))
        elif key in ("if", "OR", "AND", "NOT", "custom_trigger_tooltip"):
            inner = core_requirements(value)
            if inner:
                kept.append((key, inner))
    return kept


# Kyiv, Zaporizhzhia and realm size apply to both displayed routes.
rus_allow = named_block(named_block(read("decisions/RuthenianNation.txt"), "ruthenian_nation"), "allow")
rus_items = parse(rus_allow)[0][1]
either = [value for key, value in rus_items if key == "OR"]
assert len(either) == 1 and [key for key, _ in either[0]] == ["custom_trigger_tooltip", "custom_trigger_tooltip"]
for name in ("kyiv", "zaporizhia", "diplomat", "regional_cores", "realm_size"):
    key = f"rip_rus_form_{name}_tt"
    assert rus_allow.count(f"tooltip = {key}") == 1, key
    for language in ("english", "french", "german", "spanish"):
        loc = read(f"localisation/replace/RIP_shared_ruthenian_content_l_{language}.yml")
        assert f" {key}:0 " in loc, (language, key)


world = FormationWorld()
country = world.country("KIE")
heartland = {"280", "283"}
lands = heartland | {"261", "279", "289", "291"}
for nation, filename in (("ruthenian_nation", "RuthenianNation"), ("kuyaba_nation", "KuyabaNation")):
    allow = named_block(named_block(read(f"decisions/{filename}.txt"), nation), "allow")
    requirements = core_requirements(parse(allow)[0][1])
    for world.year in (1774, 1775):
        for country["dip"] in (4, 5):
            needed = heartland if country["dip"] == 5 else lands
            if nation == "kuyaba_nation" and world.year >= 1775:
                needed = needed - {"291"}
            for count in range(len(lands) + 1):
                for owned in combinations(lands, count):
                    country["cores"] = set(owned)
                    assert world.gate(requirements, country) == (needed <= country["cores"]), (nation, world.year, country["dip"], owned)
print("PASS: regional formations exclude restored Rus, four naming paths follow the tag reset, 512 core scenarios.")
