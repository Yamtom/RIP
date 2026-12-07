"""Check that historic progress opens roads and the decision commits the country."""

import re

from clausewitz_testlib import named_block, normalized, read


def main():
    decisions = read("decisions/ChernihivPaths.txt")
    progress = read("common/scripted_effects/chr_path_progress_effects.txt")
    effects = read("common/scripted_effects/chr_path_effects.txt")
    triggers = read("common/scripted_triggers/chr_chr_path_triggers.txt")
    events = normalized(read("events/RIP_CHR_ChernihivHistorical.txt"))
    assert "NOT = { has_country_flag = chr_path_chosen }" in normalized(
        named_block(triggers, "chr_at_the_crossroads")
    )
    commit = normalized(
        named_block(effects, "chr_take_the_road_effect")
    )
    assert "set_country_flag = chr_path_chosen" in commit
    tooltip = "chr_path_exclusive_choice_tt"
    assert f"custom_tooltip = {tooltip}" in commit
    for path in (
        "localisation/RIP_CHR_realm_l_english.yml",
        "localisation/replace/RIP_CHR_content_l_french.yml",
        "localisation/replace/RIP_CHR_content_l_german.yml",
        "localisation/replace/RIP_CHR_content_l_spanish.yml",
    ):
        assert re.search(rf"(?m)^ +{tooltip}:0 \"[^\"]+\"", read(path)), path
    for road, reform in (
        ("towns", "desna_staple"),
        ("houses", "magistrat_rule"),
        ("chancery", "kanceliaryst_republic"),
    ):
        decision = named_block(decisions, f"chr_road_of_the_{road}")
        assert normalized(named_block(decision, "potential")) == (
            "potential = { chr_at_the_crossroads = yes "
            f"NOT = {{ has_country_flag = chr_road_{road}_open }} "
            f"check_variable = {{ which = chr_{reform}_progress value = 40 }} }}"
        )
        assert f"chr_can_take_{road}_road = yes" in normalized(
            named_block(decision, "allow")
        )
        assert "chr_take_the_road_effect = yes" in normalized(
            named_block(decision, "effect")
        )
        gain = f"chr_gain_{reform}_effect"
        assert normalized(named_block(progress, gain)) == (
            f"{gain} = {{ change_variable = "
            f"{{ which = chr_{reform}_progress value = $AMOUNT$ }} }}"
        )
        assert re.search(rf"\b{gain} = \{{ AMOUNT = [1-9]\d* \}}", events)
    print("PASS Chernihiv road progress and exclusive decision contracts")


if __name__ == "__main__":
    main()
