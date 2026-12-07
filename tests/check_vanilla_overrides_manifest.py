"""Verify that every allowlisted RIP file overriding vanilla EU4 1.37.5 is documented cleanly.

Asserted:
  - tools/data/vanilla_overrides_manifest.json passes schema validation (schema_version=1,
    vanilla_version='1.37.5', sorted unique paths, 64-hex SHA-256 digests, non-empty
    reason, valid sync_check reference if set);
  - Offline (always): every declared override exists in ROOT, matches its recorded
    mod_sha256 (ignoring uniform LF/CRLF conversion for mod scripts), and differs from vanilla_sha256 (no byte-identical shadow copies);
  - With installed EU4 (when vanilla_root() is present): the allowlisted runtime inventory
    matches the manifest 1-to-1 (no unlisted override, no stale deleted entry), and every
    vanilla_sha256 matches the installed game file (detects EU4 patch drift).

Planted: synthetic checks verify rejection of an unlisted override, stale mod_sha256,
vanilla hash drift, a byte-identical shadow copy, and an empty reason.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from clausewitz_testlib import vanilla_root  # noqa: E402
from tools.build_release_package import collect_inventory, load_policy  # noqa: E402

MANIFEST_PATH = ROOT / "tools/data/vanilla_overrides_manifest.json"
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_manifest_schema(manifest: dict, root: Path = ROOT, check_sync_files: bool = True) -> dict[str, dict]:
    """Validate manifest structure and return entries keyed by path."""
    assert manifest.get("schema_version") == 1, f"Unsupported schema_version: {manifest.get('schema_version')}"
    assert manifest.get("vanilla_version") == "1.37.5", f"Unexpected vanilla_version: {manifest.get('vanilla_version')}"
    required = list(manifest.get("required_fields") or [])
    assert required == ["path", "category", "vanilla_sha256", "mod_sha256", "reason", "sync_check"], (
        f"Unexpected required_fields: {required}"
    )
    entries = manifest.get("overrides")
    assert isinstance(entries, list) and entries, "Manifest overrides list must be non-empty"

    paths: list[str] = []
    by_path: dict[str, dict] = {}
    for entry in entries:
        missing = [f for f in required if f not in entry]
        assert not missing, f"Override entry missing required fields {missing}: {entry}"
        rel = entry["path"]
        assert isinstance(rel, str) and rel and not rel.startswith("/") and "\\" not in rel, (
            f"Invalid override relative path: {rel!r}"
        )
        assert rel not in by_path, f"Duplicate override entry: {rel}"
        expected_cat = rel.split("/", 1)[0]
        assert entry["category"] == expected_cat, (
            f"{rel}: category {entry['category']!r} != top dir {expected_cat!r}"
        )
        for digest_key in ("vanilla_sha256", "mod_sha256"):
            digest = entry[digest_key]
            assert isinstance(digest, str) and HEX64_RE.match(digest), (
                f"{rel}: invalid {digest_key}: {digest!r}"
            )
        assert entry["mod_sha256"] != entry["vanilla_sha256"], (
            f"{rel}: byte-identical shadow copy of vanilla (mod_sha256 == vanilla_sha256)"
        )
        reason = entry["reason"]
        assert isinstance(reason, str) and reason.strip(), f"{rel}: reason must be non-empty"
        sync_check = entry["sync_check"]
        if sync_check is not None:
            assert isinstance(sync_check, str) and sync_check.strip(), f"{rel}: invalid sync_check {sync_check!r}"
            if check_sync_files:
                assert (root / sync_check).is_file(), f"{rel}: sync_check missing on disk: {sync_check}"
        paths.append(rel)
        by_path[rel] = entry

    assert paths == sorted(paths), "Manifest overrides must be sorted lexicographically by path"
    return by_path


def _alternate_mod_script_hash(path: Path, data: bytes) -> str | None:
    # Git can convert line endings in these scripts at checkout. Never normalize
    # binaries, installed vanilla bytes, or a deliberately mixed-ending script.
    if path.suffix.lower() not in {'.txt', '.gui'} or b'\0' in data:
        return None
    lf = data.replace(b'\r\n', b'\n')
    if b'\r' in lf or b'\n' not in lf:
        return None
    if lf != data:
        if lf.replace(b'\n', b'\r\n') != data:
            return None
        alternate = lf
    else:
        alternate = lf.replace(b'\n', b'\r\n')
    return hashlib.sha256(alternate).hexdigest()


def validate_offline(by_path: dict[str, dict], root: Path = ROOT) -> None:
    """Verify every documented override exists in root with matching mod_sha256 under its checkout line-ending policy."""
    for rel, entry in by_path.items():
        mod_file = root / rel
        assert mod_file.is_file(), f"Documented override missing in workspace: {rel}"
        data = mod_file.read_bytes()
        actual_mod_sha = hashlib.sha256(data).hexdigest()
        assert (actual_mod_sha == entry["mod_sha256"]
                or _alternate_mod_script_hash(mod_file, data) == entry["mod_sha256"]), (
            f"{rel}: mod_sha256 drift (manifest={entry['mod_sha256'][:12]}..., disk={actual_mod_sha[:12]}...)"
        )


def validate_against_vanilla(by_path: dict[str, dict], runtime_paths: list[str], vroot: Path) -> int:
    """Assert 1-to-1 bijection between runtime overrides and manifest, and matching vanilla SHA-256s."""
    actual_overrides = {rel for rel in runtime_paths if (vroot / rel).is_file()}
    manifest_paths = set(by_path)
    unlisted = sorted(actual_overrides - manifest_paths)
    stale = sorted(manifest_paths - actual_overrides)
    assert not unlisted, f"Unlisted vanilla overrides not in manifest ({len(unlisted)}): {unlisted[:10]}"
    assert not stale, f"Manifest overrides no longer overriding vanilla ({len(stale)}): {stale[:10]}"

    for rel in sorted(actual_overrides):
        actual_vsha = _sha256_file(vroot / rel)
        recorded_vsha = by_path[rel]["vanilla_sha256"]
        assert actual_vsha == recorded_vsha, (
            f"{rel}: vanilla_sha256 drift (manifest={recorded_vsha[:12]}..., installed={actual_vsha[:12]}...)"
        )
    return len(actual_overrides)


def _assert_raises(fn, label: str) -> None:
    try:
        fn()
    except AssertionError:
        return
    raise AssertionError(f"Expected failure was not caught: {label}")


def planted() -> None:
    with tempfile.TemporaryDirectory(prefix="rip_overrides_manifest_") as tmp:
        tmp_path = Path(tmp)
        mod_dir = tmp_path / "mod"
        van_dir = tmp_path / "van"
        (mod_dir / "common").mkdir(parents=True)
        (van_dir / "common").mkdir(parents=True)
        (mod_dir / "common/override.txt").write_bytes(b"mod_val = 2\n")
        (van_dir / "common/override.txt").write_bytes(b"mod_val = 1\n")
        m_sha = _sha256_file(mod_dir / "common/override.txt")
        v_sha = _sha256_file(van_dir / "common/override.txt")

        good_manifest = {
            "schema_version": 1,
            "vanilla_version": "1.37.5",
            "required_fields": ["path", "category", "vanilla_sha256", "mod_sha256", "reason", "sync_check"],
            "overrides": [
                {
                    "path": "common/override.txt",
                    "category": "common",
                    "vanilla_sha256": v_sha,
                    "mod_sha256": m_sha,
                    "reason": "Synthetic override test.",
                    "sync_check": None,
                }
            ],
        }
        good_map = validate_manifest_schema(good_manifest, root=mod_dir, check_sync_files=False)
        validate_offline(good_map, root=mod_dir)
        assert validate_against_vanilla(good_map, ["common/override.txt"], van_dir) == 1

        # (a) Unlisted override rejected
        (mod_dir / "common/extra.txt").write_bytes(b"x = 2\n")
        (van_dir / "common/extra.txt").write_bytes(b"x = 1\n")
        _assert_raises(
            lambda: validate_against_vanilla(good_map, ["common/override.txt", "common/extra.txt"], van_dir),
            "unlisted override",
        )

        # (b) Stale mod_sha256 rejected
        (mod_dir / "common/override.txt").write_bytes(b"mod_val = 999\n")
        _assert_raises(lambda: validate_offline(good_map, root=mod_dir), "stale mod_sha256")
        (mod_dir / "common/override.txt").write_bytes(b"mod_val = 2\n")

        # A checkout may use the other uniform EOL convention; content changes
        # and mixed line endings still cannot masquerade as such a conversion.
        override = mod_dir / "common/override.txt"
        override.write_bytes(b"mod_val = 2\r\n")
        validate_offline(good_map, root=mod_dir)
        crlf_map = {"common/override.txt": {**good_map["common/override.txt"], "mod_sha256": _sha256_file(override)}}
        override.write_bytes(b"mod_val = 2\n")
        validate_offline(crlf_map, root=mod_dir)
        assert _alternate_mod_script_hash(Path("flag.tga"), b"x\r\ny\r\n") is None
        assert _alternate_mod_script_hash(override, b"x\r\ny\n") is None
        (van_dir / "common/override.txt").write_bytes(b"mod_val = 1\r\n")
        _assert_raises(lambda: validate_against_vanilla(good_map, ["common/override.txt"], van_dir),
                       "installed vanilla EOL drift")

        # (c) Vanilla hash drift rejected
        (van_dir / "common/override.txt").write_bytes(b"mod_val = 1 # patch\n")
        _assert_raises(
            lambda: validate_against_vanilla(good_map, ["common/override.txt"], van_dir),
            "vanilla hash drift",
        )

        # (d) Byte-identical shadow copy rejected
        bad_shadow = json.loads(json.dumps(good_manifest))
        bad_shadow["overrides"][0]["mod_sha256"] = v_sha
        _assert_raises(
            lambda: validate_manifest_schema(bad_shadow, root=mod_dir, check_sync_files=False),
            "byte-identical shadow copy",
        )

        # (e) Empty reason rejected
        bad_reason = json.loads(json.dumps(good_manifest))
        bad_reason["overrides"][0]["reason"] = "   "
        _assert_raises(
            lambda: validate_manifest_schema(bad_reason, root=mod_dir, check_sync_files=False),
            "empty reason",
        )


def main() -> None:
    planted()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_path = validate_manifest_schema(manifest, root=ROOT, check_sync_files=True)
    validate_offline(by_path, root=ROOT)

    vroot = vanilla_root()
    if vroot is None:
        print(f"SKIP: installed EU4 missing; verified {len(by_path)} manifest entries offline only.")
        return

    policy = load_policy()
    included, _, errors = collect_inventory(ROOT, policy)
    assert not errors, f"Release inventory errors: {errors}"
    runtime_paths = [entry["path"] for entry in included]
    checked = validate_against_vanilla(by_path, runtime_paths, vroot)
    print(f"VANILLA OVERRIDES MANIFEST PASS: {checked} allowlisted overrides verified against EU4 {manifest['vanilla_version']}.")


if __name__ == "__main__":
    main()
