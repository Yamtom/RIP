"""Refresh the four-language RIP style profile and resume the draft review."""
from pathlib import Path
import subprocess
import sys


def main() -> int:
    tools = Path(__file__).resolve().parent
    profile = tools.parent / "diagnostics/local_review/style_profile/role_review"
    stages = (
        ("train_vanilla_style.py", "--out-dir", str(profile), "--min-words", "1"),
        ("audit_eu4_loc.py", "--from-outliers", str(profile / "rip_style_outliers.csv"),
         "--language=", "--style-model", "bonsai-2:27b", "--style-limit", "100000",
         "--include-generated"),
    )
    for stage in stages:
        result = subprocess.run([sys.executable, "-B", "-u", str(tools / stage[0]), *stage[1:]])
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
