"""Every generator in tools/build_*.py must be registered and still produce what the repo holds.

Generated scripts, GUI, localisation and art are owned by their generators: a hand edit
to an output, or a source change without regeneration, is undone silently by the next
run. All build_*.py generators are declared in tools/data/generators_registry.json and
verified through one unified currency gate.

Asserted:
  - tools/data/generators_registry.json matches tools/build_*.py 1-to-1 (no missing or
    unregistered generators), passes schema validation, and all declared inputs, outputs,
    and owner_test paths exist on disk;
  - every generator runs in check mode (`cli_check`, `cli_check_vanilla`, or `owner_test_only`);
  - every check mode exits 0 (a generator with needs_game=true skips when vanilla_root is None);
  - a check mode writes nothing: `git status --porcelain` is the same before and after.

Planted: an unregistered generator, a generator without --check, and one whose check fails,
are all reported.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from clausewitz_testlib import ROOT, vanilla_root

REGISTRY_PATH = ROOT / "tools/data/generators_registry.json"
VALID_CHECK_MODES = {"cli_check", "cli_check_vanilla", "owner_test_only"}
CHECK_FLAG = "--check"


def generators(tools: Path) -> list[Path]:
    return sorted(tools.glob("build_*.py"))


def load_registry(path: Path = REGISTRY_PATH, root: Path = ROOT) -> dict[str, dict]:
    """Load and validate tools/data/generators_registry.json; return map by script basename."""
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data.get("schema_version") == 1, f"Unsupported registry schema_version: {data.get('schema_version')}"
    required = list(data.get("required_fields") or [])
    assert required, "generators_registry.json missing required_fields"
    entries = data.get("generators")
    assert isinstance(entries, list) and entries, "generators_registry.json missing generators list"

    by_name: dict[str, dict] = {}
    for entry in entries:
        missing = [field for field in required if field not in entry]
        assert not missing, f"Registry entry missing required fields {missing}: {entry}"
        script_rel = entry["script"]
        assert isinstance(script_rel, str) and script_rel.startswith("tools/build_") and script_rel.endswith(".py"), (
            f"Invalid generator script path: {script_rel}"
        )
        name = Path(script_rel).name
        assert name not in by_name, f"Duplicate registry entry for {script_rel}"
        assert (root / script_rel).is_file(), f"Registered generator script missing on disk: {script_rel}"
        assert entry["check_mode"] in VALID_CHECK_MODES, (
            f"{script_rel}: invalid check_mode {entry['check_mode']!r}"
        )
        assert isinstance(entry["needs_game"], bool), f"{script_rel}: needs_game must be bool"
        assert isinstance(entry["description"], str) and entry["description"].strip(), (
            f"{script_rel}: description must be non-empty"
        )
        for field in ("inputs", "outputs"):
            vals = entry[field]
            assert isinstance(vals, list), f"{script_rel}: {field} must be a list"
            for rel in vals:
                assert (root / rel).exists(), f"{script_rel}: declared {field[:-1]} missing on disk: {rel}"
        if entry["category"] != "packaging":
            assert entry["outputs"], f"{script_rel}: outputs must not be empty"
        owner_test = entry["owner_test"]
        if owner_test is not None:
            assert (root / owner_test).is_file(), f"{script_rel}: owner_test missing on disk: {owner_test}"
        by_name[name] = entry
    return by_name


def validate_bijection(tools: Path, registry: dict[str, dict]) -> None:
    """Assert 1-to-1 correspondence between tools/build_*.py and generators_registry.json."""
    actual = {p.name for p in generators(tools)}
    declared = set(registry)
    unregistered = sorted(actual - declared)
    missing = sorted(declared - actual)
    assert not unregistered, f"Unregistered generators in {tools}: {unregistered}"
    assert not missing, f"Registry lists generators that no longer exist: {missing}"


def command(script: Path, vanilla: Path | None, entry: dict | None = None) -> list[str] | str:
    """Return argv to run for a registered generator, or a diagnostic explaining a skip/failure."""
    if entry is None:
        return f"FAIL: {script.name} is not registered in {REGISTRY_PATH.relative_to(ROOT).as_posix()}"
    if entry["needs_game"] and vanilla is None:
        return "SKIP: needs the installed game (set EU4_DIR); not verified"
    mode = entry["check_mode"]
    if mode == "owner_test_only":
        owner = entry["owner_test"]
        return f"SKIP: checked via owner test ({owner}); no standalone CLI check"
    argv = list(entry["check_args"] or [])
    if "<vanilla>" in argv:
        if vanilla is None:
            return "SKIP: needs the installed game"
        argv = [str(vanilla) if arg == "<vanilla>" else arg for arg in argv]
    if CHECK_FLAG in argv and CHECK_FLAG not in script.read_text(encoding="utf-8", errors="replace"):
        return f"FAIL: {script.name} has no {CHECK_FLAG} mode in code despite registry declaration"
    return [sys.executable, "-B", str(script), *argv]


def run(script: Path, vanilla: Path | None, cwd: Path, entry: dict | None = None) -> tuple[str, bool, str]:
    argv = command(script, vanilla, entry)
    if isinstance(argv, str):
        return script.name, not argv.startswith("FAIL"), argv
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    res = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                         encoding="utf-8", errors="replace", env=env)
    tail = (res.stdout.strip().splitlines() or [""])[-1] if res.returncode == 0 else \
        "\n    ".join((res.stdout + res.stderr).strip().splitlines()[-6:])
    if res.returncode == 0:
        skipped = [line for line in res.stdout.splitlines() if line.lstrip().startswith("SKIP")]
        if skipped:
            tail = skipped[0].strip()
    return script.name, res.returncode == 0, tail


def check(tools: Path, vanilla: Path | None, cwd: Path, registry: dict[str, dict]) -> list[tuple[str, bool, str]]:
    scripts = generators(tools)
    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as pool:
        return list(pool.map(lambda s: run(s, vanilla, cwd, registry.get(s.name)), scripts))


def git_status() -> str | None:
    try:
        return subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"],
                              cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def planted(real_registry: dict[str, dict]) -> None:
    def fake_entry(name: str) -> dict:
        return {
            "script": f"tools/{name}",
            "category": "test",
            "check_mode": "cli_check",
            "check_args": ["--check"],
            "needs_game": False,
            "owner_test": None,
            "inputs": [],
            "outputs": ["dummy"],
            "description": "Planted test entry",
        }

    with tempfile.TemporaryDirectory(prefix="rip_generators_") as temporary:
        tools = Path(temporary)
        (tools / "build_no_check.py").write_text("print('writes always')\n", encoding="utf-8")
        (tools / "build_stale.py").write_text(
            "import sys\nassert '--check' in sys.argv\nraise SystemExit('STALE: planted')\n",
            encoding="utf-8")
        (tools / "build_current.py").write_text(
            "import sys\nassert '--check' in sys.argv\nprint('CURRENT')\n", encoding="utf-8")
        (tools / "build_unregistered.py").write_text(
            "import sys\nassert '--check' in sys.argv\nprint('UNREGISTERED')\n", encoding="utf-8")
        fake_reg = {
            "build_current.py": fake_entry("build_current.py"),
            "build_no_check.py": fake_entry("build_no_check.py"),
            "build_stale.py": fake_entry("build_stale.py"),
        }
        try:
            validate_bijection(tools, fake_reg)
        except AssertionError:
            pass
        else:
            raise AssertionError("validate_bijection must reject unregistered build_unregistered.py")

        verdict = {name: ok for name, ok, _ in check(tools, None, tools, fake_reg)}
        assert verdict == {
            "build_current.py": True,
            "build_no_check.py": False,
            "build_stale.py": False,
            "build_unregistered.py": False,
        }, verdict

    # Without the game, a game-bound generator is skipped and said so, not run.
    skipped = command(ROOT / "tools/build_ro_policy_icon.py", None, real_registry["build_ro_policy_icon.py"])
    assert isinstance(skipped, str) and skipped.startswith("SKIP"), skipped


def main() -> None:
    tools = ROOT / "tools"
    registry = load_registry(REGISTRY_PATH, ROOT)
    validate_bijection(tools, registry)
    planted(registry)

    before = git_status()
    results = check(tools, vanilla_root(), ROOT, registry)
    after = git_status()

    failures = [(name, detail) for name, ok, detail in results if not ok]
    for name, ok, detail in results:
        state = "FAIL" if not ok else "SKIP" if detail.startswith("SKIP") else "PASS"
        print(f"{state}: {name}: {detail}")
    if before is not None and before != after:
        changed = sorted(set(after.splitlines()) ^ set(before.splitlines()))
        failures.append(("check modes", "wrote files: " + "; ".join(changed)))
    elif before is None:
        print("SKIP: git unavailable; did not verify that check modes write nothing")
    assert not failures, "\n".join(f"{name}: {detail}" for name, detail in failures)
    skipped = sum(detail.startswith("SKIP") for _, _, detail in results)
    print(f"GENERATORS CURRENT: {len(results)} registered & verified, {skipped} skipped in whole or in part")


if __name__ == "__main__":
    main()
