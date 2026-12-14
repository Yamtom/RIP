"""Single registration for the three monuments and safe text-save cleanup."""

from collections import Counter
import re
import sys

from clausewitz_testlib import ROOT, vanilla_root

sys.path.insert(0, str(ROOT / "tools"))
from build_monument_overrides import CATALOGUE, build
from repair_duplicate_monuments import PROJECTS, repair


def definitions(text):
    return Counter(re.findall(r"(?m)^([a-z][a-z0-9_]*)\s*=\s*\{", text))


def check_catalogue():
    installed = vanilla_root()
    catalogue = (ROOT / CATALOGUE).read_text(encoding="utf-8")
    paths = {}
    if installed:
        paths.update({p.name: p for p in (installed / CATALOGUE.parent).glob("*.txt")})
        donor = (installed / CATALOGUE).read_text(encoding="utf-8-sig")
        assert definitions(catalogue) == definitions(donor)
        assert catalogue == build(installed)
    paths.update({p.name: p for p in (ROOT / CATALOGUE.parent).glob("*.txt")})
    counts = Counter()
    for path in paths.values():
        counts.update(definitions(path.read_text(encoding="utf-8-sig")))
    for project in PROJECTS:
        assert counts[project.decode()] == 1, project


def check_save_repair():
    anchor = (
        b"\tkiev_pechersk_lavra={\n\t\tprovince=280\n\t\tdevelopment_tier=2\n"
        b"\t\tdate_built=1051.1.1\n\t\tdate_destroyed=1.1.1\n\t}\n"
    )
    duplicate = (
        b"\tkiev_pechersk_lavra={\n\t\tdevelopment_tier=1\n"
        b"\t\tdate_built=1.1.1\n\t\tdate_destroyed=1.1.1\n\t}\n"
    )
    name = b'\t\t\t"kiev_pechersk_lavra"\n'
    queue = b'\t\tconstruction={\n\t\t\tgreat_projects="kiev_pechersk_lavra"\n\t\t}\n'
    head = b"EU4txt\ngreat_projects={\n"
    provinces = b"}\nprovinces={\n-280={\n\t\tgreat_projects={\n"
    source = head + anchor + duplicate + provinces + name * 2 + b"\t\t}\n" + queue + b"}\n}\n"
    target, fixed = repair(source)
    assert fixed == [("kiev_pechersk_lavra", 280, 2)]
    assert target == head + anchor + provinces + name + b"\t\t}\n" + queue + b"}\n}\n"
    assert repair(target) == (target, [])
    try:
        repair(source.replace(b"development_tier=1", b"development_tier=3"))
    except ValueError as error:
        assert "upgraded" in str(error)
    else:
        raise AssertionError("Possible upgraded duplicate was silently deleted")


check_catalogue()
check_save_repair()
print("MONUMENT CATALOGUE PASS: single registered projects and intact save upgrades")
