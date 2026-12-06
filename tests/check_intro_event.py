"""Exercise the introductory event's country gate; EU4 startup remains a runtime check."""

from church_testlib import World, parse
from clausewitz_testlib import named_block, read

hook = named_block(read("common/on_actions/RIP_shared_intro_on_actions.txt"), "on_startup")
assert named_block(hook, "events").split() == ["events", "=", "{", "rip_intro.1", "}"]
event = dict(parse(read("events/RIP_shared_ruthenian_Intro.txt")))["country_event"]
fields = dict(event)
assert fields["id"] == "rip_intro.1" and fields["is_triggered_only"] == "yes"
assert "hidden" not in fields
assert fields["immediate"] == [("set_country_flag", "rip_intro_seen")]

world = World()
for tag in ("KIE", "CHR", "UZH", "PLT", "ZAZ"):
    country = world.country(tag)
    assert world.gate(fields["trigger"], country), tag
    world.execute(fields["immediate"], country)
    assert not world.gate(fields["trigger"], country), tag

ai = world.country("HLC")
ai["ai"] = True
assert not world.gate(fields["trigger"], ai)
assert not world.gate(fields["trigger"], world.country("POL"))

for language in ("english", "french", "german", "spanish"):
    text = read(f"localisation/RIP_shared_ruthenian_intro_l_{language}.yml")
    for key in ("rip_intro.1.t", "rip_intro.1.d", "rip_intro.1.a"):
        assert f"{key}:0 " in text, (language, key)
print("INTRO PASS: human country gate, saved flag and four language files; runtime unverified")
