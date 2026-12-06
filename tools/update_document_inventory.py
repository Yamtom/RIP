"""Update the GDD's source-derived inventory; use --check to detect drift."""

import argparse
import ast
from pathlib import Path
import re

from audit_event_links import inventory as event_inventory
from event_layout import ROOT, statements

START = "<!-- RIP_INVENTORY_START -->"
END = "<!-- RIP_INVENTORY_END -->"
DOCUMENT = Path("docs/GAME_DESIGN_DOCUMENT.uk.md")


def inventory(root: Path) -> tuple[list[str], int, int, int]:
    tags = []
    for path in sorted((root / "common" / "country_tags").glob("*.txt")):
        for key, _ in statements(path.read_text(encoding="utf-8")):
            if re.fullmatch(r"[A-Z0-9]{3}", key):
                tags.append(key)
            elif key != "#tail":
                raise ValueError(f"Unexpected country tag assignment: {path}: {key}")
    if len(tags) != len(set(tags)):
        raise ValueError("Duplicate country tag registrations")

    tree = ast.parse((root / "tests" / "run_all_tests.py").read_text(encoding="utf-8"))
    assignments = [
        node for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "scripts" for target in node.targets)
    ]
    if len(assignments) != 1:
        raise ValueError("Expected exactly one scripts list in tests/run_all_tests.py")
    registered = ast.literal_eval(assignments[0].value)
    if not isinstance(registered, list) or not all(isinstance(item, str) for item in registered):
        raise ValueError("Expected a list of test paths")
    discovered = {
        path.relative_to(root).as_posix()
        for path in (root / "tests").glob("check_*.py")
    }
    test_count = len(registered) + len(discovered - set(registered))
    event_files = list((root / "events").glob("*.txt"))
    return sorted(tags), len(event_files), len(event_inventory(root)), test_count


def update_document(text: str, root: Path) -> str:
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("Expected one pair of inventory markers")
    start = text.index(START) + len(START)
    end = text.index(END)
    if start > end:
        raise ValueError("Inventory markers are out of order")
    tags, event_files, events, tests = inventory(root)
    content = (
        f"\n- Реєстрації тегів мода: **{len(tags)}** ({', '.join(f'`{tag}`' for tag in tags)}).\n"
        f"- Події: **{events}** визначень у **{event_files}** файлах `events/*.txt`.\n"
        f"- Гейт: **{tests}** перевірок; кількість не означає, що вони пройшли.\n"
    )
    return text[:start] + content + text[end:]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the inventory is stale")
    args = parser.parse_args()
    path = ROOT / DOCUMENT
    with path.open(encoding="utf-8", newline="") as file:
        old = file.read()
    newline = "\r\n" if "\r\n" in old else "\n"
    updated = update_document(old.replace("\r\n", "\n"), ROOT).replace("\n", newline)
    if args.check:
        if old != updated:
            raise SystemExit(f"STALE: {DOCUMENT}; run python -B tools/update_document_inventory.py")
        print(f"PASS: {DOCUMENT}")
    elif old != updated:
        with path.open("w", encoding="utf-8", newline="") as file:
            file.write(updated)
        print(f"UPDATED: {DOCUMENT}")
    else:
        print(f"CURRENT: {DOCUMENT}")


if __name__ == "__main__":
    main()
