"""Every generator in tools/build_*.py must still produce what the repository holds.

Generated scripts, GUI, localisation and art are owned by their generators: a hand edit
to an output, or a source change without regeneration, is undone silently by the next
run. Until 4 December 2026 the gate ran only a few of these `--check` modes, and four
generators had drifted unnoticed (CRLF from core.autocrlf, a disaster with no sprite,
an icon built from a religion frame that was later redrawn, French text typed into a
generated file instead of tools/data/french_generated_loc.json).

Asserted:
  - every tools/build_*.py has a check mode, or is listed in SPECIAL with the reason;
  - every check mode exits 0 (a generator that needs the installed game may say SKIP);
  - a check mode writes nothing: `git status --porcelain` is the same before and after.

Planted: a generator without --check, and one whose check fails, are both reported.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from clausewitz_testlib import ROOT, vanilla_root

# Generators whose check is not `<tool> --check`. Value: argv after the script, or None
# when another gate test runs the check itself (name the test in the comment).
SPECIAL = {
    # Subcommands; tests/check_colonial_names.py runs builder.install(vanilla, check=True).
    "build_colonial_names.py": None,
    # Needs the vanilla root as a positional argument; filled in below.
    "build_kyiv_idea_overrides.py": ["--check", "<vanilla>"],
}
CHECK_FLAG = "--check"
# Their check exits non-zero without the installed game (they read native art or GUI).
# Without the game they are skipped and named; the others say SKIP themselves.
NEEDS_GAME = {
    "build_government_status_ui.py",
    "build_ro_panel_art.py",
    "build_ro_policy_icon.py",
    "build_runtime_scope_fixes.py",
}


def generators(tools: Path) -> list[Path]:
    return sorted(tools.glob("build_*.py"))


def command(script: Path, vanilla: Path | None) -> list[str] | str | None:
    """argv to run, None if another test covers it, or a str explaining a skip/failure."""
    if script.name in NEEDS_GAME and vanilla is None:
        return "SKIP: needs the installed game (set EU4_DIR); not verified"
    if script.name in SPECIAL:
        argv = SPECIAL[script.name]
        if argv is None:
            return None
        if "<vanilla>" in argv:
            if vanilla is None:
                return "SKIP: needs the installed game"
            argv = [str(vanilla) if a == "<vanilla>" else a for a in argv]
        return [sys.executable, "-B", str(script), *argv]
    if CHECK_FLAG not in script.read_text(encoding="utf-8", errors="replace"):
        return f"FAIL: {script.name} has no {CHECK_FLAG} mode; add one or list it in SPECIAL"
    return [sys.executable, "-B", str(script), CHECK_FLAG]


def run(script: Path, vanilla: Path | None, cwd: Path) -> tuple[str, bool, str]:
    argv = command(script, vanilla)
    if argv is None:
        return script.name, True, "covered by its own gate test"
    if isinstance(argv, str):
        return script.name, not argv.startswith("FAIL"), argv
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    res = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                         encoding="utf-8", errors="replace", env=env)
    tail = (res.stdout.strip().splitlines() or [""])[-1] if res.returncode == 0 else \
        "\n    ".join((res.stdout + res.stderr).strip().splitlines()[-6:])
    return script.name, res.returncode == 0, tail


def check(tools: Path, vanilla: Path | None, cwd: Path) -> list[tuple[str, bool, str]]:
    scripts = generators(tools)
    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as pool:
        return list(pool.map(lambda s: run(s, vanilla, cwd), scripts))


def git_status() -> str | None:
    try:
        return subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"],
                              cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def planted() -> None:
    with tempfile.TemporaryDirectory(prefix="rip_generators_") as temporary:
        tools = Path(temporary)
        (tools / "build_no_check.py").write_text("print('writes always')\n", encoding="utf-8")
        (tools / "build_stale.py").write_text(
            "import sys\nassert '--check' in sys.argv\nraise SystemExit('STALE: planted')\n",
            encoding="utf-8")
        (tools / "build_current.py").write_text(
            "import sys\nassert '--check' in sys.argv\nprint('CURRENT')\n", encoding="utf-8")
        verdict = {name: ok for name, ok, _ in check(tools, None, tools)}
        assert verdict == {"build_current.py": True, "build_no_check.py": False,
                           "build_stale.py": False}, verdict
    # Without the game, a game-bound generator is skipped and said so, not run.
    skipped = command(ROOT / "tools/build_ro_policy_icon.py", None)
    assert isinstance(skipped, str) and skipped.startswith("SKIP"), skipped


def main() -> None:
    planted()
    tools = ROOT / "tools"
    missing = sorted((set(SPECIAL) | NEEDS_GAME) - {p.name for p in generators(tools)})
    assert not missing, f"SPECIAL/NEEDS_GAME name generators that no longer exist: {missing}"

    before = git_status()
    results = check(tools, vanilla_root(), ROOT)
    after = git_status()

    failures = [(name, detail) for name, ok, detail in results if not ok]
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}: {name}: {detail}")
    if before is not None and before != after:
        changed = sorted(set(after.splitlines()) ^ set(before.splitlines()))
        failures.append(("check modes", "wrote files: " + "; ".join(changed)))
    elif before is None:
        print("SKIP: git unavailable; did not verify that check modes write nothing")
    assert not failures, "\n".join(f"{name}: {detail}" for name, detail in failures)
    print(f"GENERATORS CURRENT: {len(results)}/{len(results)} generators match their outputs")


if __name__ == "__main__":
    main()
