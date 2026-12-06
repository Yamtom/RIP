import subprocess
import sys
import os
import argparse
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

parser = argparse.ArgumentParser(description="Run all RIP static contracts and optionally retain complete outputs.")
parser.add_argument("--log", type=Path, help="Complete untruncated outputs for review")
args = parser.parse_args()

scripts = [
    "tests/check_encoding_guard.py",
    "tests/check_file_encoding.py",
    "tests/check_vanilla_version.py",
    "tests/check_donor_audit.py",
    "tests/check_colonial_names.py",
    "tests/check_clausewitz_braces.py",
    "tests/check_mission_coordinates.py",
    "tests/check_zaz_rada.py",
    "tests/check_zaz_het_mission_redesign.py",
    "tests/check_kyiv_mission_layout.py",
    "tests/check_hidden_events.py",
    "tests/check_idea_sets_once.py",
    "tests/check_idea_scale.py",
    "tests/check_mission_title_width.py",
    "tests/check_religion_icon_frames.py",
    "tests/check_ro_blessing_window.py",
    "tests/check_ro_policy_ui.py",
    "tests/check_ro_panel_readouts.py",
    "tests/check_ro_fervor_cycle.py",
    "tests/check_ro_history.py",
    "tests/check_old_believers.py",
    "tests/check_ro_readouts.py",
    "tests/check_ro_trade_policy.py",
    "tests/check_turov_name.py",
    "tests/check_ruthenian_capital_loss.py",
    "tests/check_uc_curia.py",
    "tests/check_faith_content_balance.py",
    "tests/check_religion_settlement.py",
    "tests/check_church_redesign.py",
    "tests/check_union_opposition.py",
    "tests/check_diocesan_union.py",
    "tests/check_eparchy_history.py",
    "tests/check_gc_synod_gates.py",
    "tests/check_uzh_local_union.py",
    "tests/check_habsburg_greek_catholic.py",
    "tests/check_uc_education_memory.py",
    "tests/check_gc_curia_window.py",
    "tests/check_gc_icon_ai.py",
    "tests/check_gc_test_harness.py",
    "tests/check_gc_pa_pacing.py",
    "tests/check_gc_capacity_ui.py",
    "tests/check_gc_synod_consequences.py",
    "tests/check_church_gui_routes.py",
    "tests/check_church_balance_protocol.py",
    "tests/check_scripted_faith_links.py",
    "tests/check_scope_iterators.py",
    "tests/check_culture_key_compatibility.py",
    "tests/check_cultural_authenticity.py",
    "tests/check_estate_layer.py",
    "tests/check_gc_privileges.py",
    "tests/check_event_modifier_layer.py",
    "tests/check_event_modifier_scale.py",
    "tests/check_defined_text_random.py",
    "tests/check_event_reachability.py",
    "tests/check_event_link_audit.py",
    "tests/check_opinion_modifier_layer.py",
    "tests/check_province_names.py",
    "tests/check_government_reforms.py",
    "tests/check_government_registry_sync.py",
    "tests/check_uzh_states_general.py",
    "tests/check_government_reform_fixture.py",
    "tests/check_government_reviews.py",
    "tests/check_government_names.py",
    "tests/check_ruthenian_government_ui.py",
    "tests/check_government_status_ui.py",
    "tests/check_government_ability_icons.py",
    "tests/check_hlc_ordinances.py",
    "tests/check_hlc_path_gates.py",
    "tests/check_chr_branch_switching.py",
    "tests/check_glossary.py",
    "tests/check_claim_pacing.py",
    "tests/check_branch_ux_and_deadlocks.py",
    "tests/check_player_localisation_qa.py",
    "tests/check_ui_viewport_and_states.py",
    "tests/check_vanilla_mission_sync.py",
    "tests/check_vanilla_overrides_manifest.py",
    "tests/check_ruthenian_mission_series.py",
    "tests/check_plc_ruthenian_branches.py",
    "tests/check_subject_cb_limits.py",
    "tests/check_border_principalities.py",
    "tests/check_steppe_expansions.py",
    "tests/check_docs_language.py",
    "tests/check_release_package.py",
    "tests/check_generators_current.py",
    "tests/check_script_layer.py"
]

def verdict(returncode, output):
    """A check that said SKIP and exited 0 verified only part of its contract: not a pass."""
    if returncode:
        return "FAIL"
    return "SKIP" if any(line.lstrip().startswith("SKIP") for line in output.splitlines()) else "PASS"


assert [verdict(0, "ok"), verdict(0, "x\n  SKIP: no game"), verdict(1, "SKIP: no game")] == ["PASS", "SKIP", "FAIL"]

registered = set(scripts)
scripts += sorted(path.as_posix() for path in Path('tests').glob('check_*.py') if path.as_posix() not in registered)

all_ok = True
failed = []
skipped = []
complete_output = []
for s in scripts:
    res = subprocess.run([sys.executable, "-B", s], capture_output=True, text=True, encoding="utf-8", errors="replace",
                         env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    state = verdict(res.returncode, res.stdout + "\n" + res.stderr)
    heading = f"=== {s} -> Exit code {res.returncode} {state} ==="
    complete_output.append(f"{heading}\n{res.stdout}\n{res.stderr}\n")
    print(heading, flush=True)
    if res.stdout:
        print(res.stdout.strip()[:400])
    if res.stderr:
        print("ERR:", res.stderr.strip()[:400])
    if state == "FAIL":
        failed.append(s)
        all_ok = False
    elif state == "SKIP":
        reason = next(line.strip() for line in (res.stdout + "\n" + res.stderr).splitlines()
                      if line.lstrip().startswith("SKIP"))
        skipped.append(f"{s}: {reason[:160]}")

# Name every red check, so a new failure cannot hide among ones already red
# (stdout above is cut at 400 characters; --log keeps the full output).
summary = (f"{len(scripts) - len(failed) - len(skipped)}/{len(scripts)} checks passed, "
           f"{len(skipped)} skipped in whole or in part, {len(failed)} failed")
print(f"\n{summary}")
for s in skipped:
    print(f"  SKIPPED: {s}")
for s in failed:
    print(f"  FAILED: {s}")
print(f"\nALL CRITICAL TESTS PASS: {all_ok}")
if args.log:
    args.log.parent.mkdir(parents=True, exist_ok=True)
    args.log.write_text("\n".join(complete_output) + f"\n{summary}\nALL CRITICAL TESTS PASS: {all_ok}\n",
                        encoding="utf-8")
    print(f"Complete output: {args.log}")
raise SystemExit(0 if all_ok else 1)
