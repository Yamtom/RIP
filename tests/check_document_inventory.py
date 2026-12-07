"""Check generated documentation counts and the handoff's text integrity."""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

from clausewitz_testlib import ROOT

sys.path.insert(0, str(ROOT / "tools"))
from update_document_inventory import END, START, inventory, update_document

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    for path in ("common/country_tags", "events", "tests"):
        (root / path).mkdir(parents=True)
    (root / "common/country_tags/01_countries.txt").write_text(
        'ABC = "countries/A.txt"\n# XYZ = "ignored"\nDEF = "countries/D.txt"\n', encoding="utf-8"
    )
    (root / "events/sample.txt").write_text(
        'namespace = test\ncountry_event = { id = test.1 }\n'
        'province_event = { id = test.2 }\n', encoding="utf-8"
    )
    (root / "tests/run_all_tests.py").write_text(
        'scripts = ["tests/check_first.py"]\n', encoding="utf-8"
    )
    for name in ("check_first.py", "check_second.py"):
        (root / "tests" / name).touch()
    assert inventory(root) == (["ABC", "DEF"], 1, 2, 2)
    text = f"before\n{START}\nstale\n{END}\nafter\n"
    result = update_document(text, root)
    assert "**2**" in result and "`ABC`, `DEF`" in result and "stale" not in result
    assert update_document(result, root) == result
    with (root / "events/sample.txt").open("a", encoding="utf-8") as file:
        file.write("country_event = { id = test.3 }\n")
    (root / "tests/check_third.py").touch()
    changed = update_document(result, root)
    assert changed != result and changed.count("**3**") == 2
    try:
        update_document("no markers", root)
    except ValueError:
        pass
    else:
        raise AssertionError("Missing inventory markers must fail")

handoff = (ROOT / "docs/HANDOFF.md").read_bytes()
assert b"\0" not in handoff
assert not re.search(rb"(?m)^(?:<{7} |={7}\r?$|>{7} )", handoff), "Unresolved merge markers in HANDOFF.md"
assert handoff.count(b"# \xd0\x9f\xd0\xb5\xd1\x80\xd0\xb5\xd0\xb4\xd0\xb0\xd1\x87\xd0\xb0 \xd0\xba\xd0\xbe\xd0\xbd\xd1\x82\xd0\xb5\xd0\xba\xd1\x81\xd1\x82\xd1\x83") == 1
subprocess.run([sys.executable, "-B", str(ROOT / "tools/update_document_inventory.py"), "--check"], check=True)
print("DOCUMENT INVENTORY PASS: source counts, stale content and handoff integrity")
