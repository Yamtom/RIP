"""Contract and reproducibility checks for the allowlisted EU4 release package."""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import tempfile
import zipfile

from clausewitz_testlib import ROOT, vanilla_root

sys.path.insert(0, str(ROOT / "tools"))
from build_release_package import (  # noqa: E402
    ART_REGISTRY_PATH,
    _image_header_info,
    _parse_gfx_sprites,
    build_package,
    collect_inventory,
    load_policy,
    verify_package,
)


def parse_ps1_string_array(text: str, var_name: str) -> list[str]:
    match = re.search(rf"\${re.escape(var_name)}\s*=\s*@\((.*?)\)", text, re.S)
    assert match, f"Missing ${var_name} in run_observer.ps1"
    return re.findall(r"'([^']+)'", match.group(1))


def test_policy_matches_observer() -> None:
    policy = load_policy()
    observer_text = (ROOT / "tests/observer/run_observer.ps1").read_text(encoding="utf-8")
    ps_dirs = parse_ps1_string_array(observer_text, "includedDirectories")
    ps_files = parse_ps1_string_array(observer_text, "includedFiles")
    assert policy["included_directories"] == ps_dirs, (
        f"Allowlisted directories drifted from run_observer.ps1: {policy['included_directories']} != {ps_dirs}"
    )
    assert policy["included_root_files"] == ps_files, (
        f"Allowlisted root files drifted from run_observer.ps1: {policy['included_root_files']} != {ps_files}"
    )


def test_art_provenance_registry() -> None:
    assert ART_REGISTRY_PATH.is_file(), f"Missing {ART_REGISTRY_PATH}"
    registry = json.loads(ART_REGISTRY_PATH.read_text(encoding="utf-8"))
    required_fields = registry["required_fields"]
    assert required_fields == ["id", "texture_path", "source", "target_size", "format", "visual_check"]
    entries = registry["entries"]
    assert len(entries) >= 30, len(entries)
    declared_sprites = {sp["sprite_id"]: sp for sp in _parse_gfx_sprites(ROOT)}
    seen_ids: set[str] = set()
    for entry in entries:
        for field in required_fields:
            assert field in entry and entry[field], f"Missing {field} in {entry}"
        sprite_id = entry["id"]
        assert sprite_id not in seen_ids, f"Duplicate provenance id: {sprite_id}"
        seen_ids.add(sprite_id)
        assert sprite_id in declared_sprites, f"Sprite id not declared in interface/*.gfx: {sprite_id}"
        tex_path = ROOT / entry["texture_path"]
        assert tex_path.is_file(), f"Missing texture_path: {entry['texture_path']}"
        dims, fmt = _image_header_info(tex_path)
        assert dims == entry["target_size"], f"{sprite_id}: {dims} != {entry['target_size']}"
        assert fmt == entry["format"], f"{sprite_id}: {fmt} != {entry['format']}"
        source_file = entry["source"].split(" (via ")[0]
        assert (ROOT / source_file).is_file(), f"Missing source art for {sprite_id}: {source_file}"


def test_inventory_and_exclusions_unreferenced() -> None:
    policy = load_policy()
    included, excluded, errors = collect_inventory(ROOT, policy)
    assert not errors, f"Inventory errors: {errors}"
    paths = {entry["path"] for entry in included}
    assert "descriptor.mod" in paths and "thumbnail.png" in paths
    for forbidden in policy["forbidden_top_level"]:
        assert not any(p == forbidden or p.startswith(forbidden + "/") for p in paths), forbidden
    assert not any(p.lower().endswith(".bak") for p in paths)
    assert not any("/Alt/" in p or "/alt2/" in p for p in paths), "Reform icon Alt/alt2 variants leaked into runtime"
    alt_excluded = [p for p in excluded if p.startswith("gfx/interface/government_reform_icons/") and ("/Alt/" in p or "/alt2/" in p)]
    assert len(alt_excluded) == 12, f"Expected 12 excluded reform icon variants, got {len(alt_excluded)}"

    # Confirm no excluded non-runtime file under allowlisted dirs is referenced by runtime scripts.
    excluded_basenames_or_paths = {p: Path(p).name for p in excluded}
    runtime_text_chunks: list[str] = []
    for entry in included:
        rel = entry["path"]
        if rel.endswith((".gfx", ".gui", ".txt", ".asset")):
            runtime_text_chunks.append((ROOT / rel).read_text(encoding="utf-8-sig", errors="replace"))
    combined = "\n".join(runtime_text_chunks)
    for rel, name in excluded_basenames_or_paths.items():
        if rel.startswith("gfx/") and rel.endswith(".png"):
            assert rel not in combined and name not in combined, (
                f"Excluded gfx PNG {rel} appears in runtime script/interface"
            )
    return included


def test_reproducible_build_and_verify() -> None:
    policy = load_policy()
    registry = json.loads(ART_REGISTRY_PATH.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
        dir1, dir2 = Path(tmp1), Path(tmp2)
        m1 = build_package(ROOT, dir1, package_name="RIP_test", policy=policy)
        m2 = build_package(ROOT, dir2, package_name="RIP_test", policy=policy)
        assert m1["archive_sha256"] == m2["archive_sha256"], "ZIP archive is not byte-for-byte reproducible"
        assert m1["inventory_fingerprint"] == m2["inventory_fingerprint"]
        assert m1["graphics_inventory"] == m2["graphics_inventory"]
        gfx_inv = m1["graphics_inventory"]
        assert gfx_inv["missing_sprite_references"] == []
        reserved_paths = {item["path"] for item in gfx_inv["reserved_engine_resources"]}
        assert any(p.startswith("gfx/flags/") and p.endswith(".tga") for p in reserved_paths)
        assert any(p.startswith("gfx/interface/ideas_EU4/") and p.endswith(".dds") for p in reserved_paths)
        src_art = gfx_inv["source_art_inventory"]
        assert src_art["assets_file_count"] > 0
        assert src_art["provenance_entry_count"] == len(registry["entries"])
        if vanilla_root() is not None:
            assert len(gfx_inv["vanilla_donors"]) > 0
            assert len(gfx_inv["vanilla_gfx_overrides"]) == 10
        verify_package(dir1 / "RIP_test.manifest.json", dir1 / "RIP_test.zip", root=ROOT, check_workspace=True, policy=policy)


def _create_fixture_repo(root: Path) -> None:
    (root / "common/scripted_triggers").mkdir(parents=True)
    (root / "common/scripted_triggers/test.txt").write_text("test_trigger = { always = yes }\n", encoding="utf-8")
    (root / "descriptor.mod").write_text(
        'name="Fixture"\npicture="thumbnail.png"\nsupported_version="v1.37.5.0"\n',
        encoding="utf-8",
    )
    (root / "thumbnail.png").write_bytes(b"PNGDATA")


def test_negative_tamper_and_forbidden_inputs() -> None:
    policy = load_policy()
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        out = Path(tmp) / "out"
        _create_fixture_repo(repo)
        build_package(repo, out, package_name="fixture", policy=policy)
        manifest_path = out / "fixture.manifest.json"
        zip_path = out / "fixture.zip"
        verify_package(manifest_path, zip_path, root=repo, check_workspace=True, policy=policy)

        # 1. Tampering manifest hash must fail.
        bad_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        bad_manifest["files"][0]["sha256"] = "0" * 64
        bad_manifest_path = out / "bad.manifest.json"
        bad_manifest_path.write_text(json.dumps(bad_manifest, indent=2) + "\n", encoding="utf-8")
        try:
            verify_package(bad_manifest_path, zip_path, policy=policy)
        except AssertionError:
            pass
        else:
            raise AssertionError("Tampered manifest hash was accepted")

        # 2. Tampering ZIP payload without updating manifest must fail.
        tampered_zip = out / "tampered.zip"
        with zipfile.ZipFile(tampered_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            with zipfile.ZipFile(zip_path, "r") as src:
                for name in src.namelist():
                    data = src.read(name)
                    if name == "thumbnail.png":
                        data = b"CORRUPT"
                    zf.writestr(name, data)
        try:
            verify_package(manifest_path, tampered_zip, policy=policy)
        except AssertionError:
            pass
        else:
            raise AssertionError("Tampered ZIP payload was accepted")

        # 3. Adding diagnostics/ entry to ZIP must fail.
        leaky_zip = out / "leaky.zip"
        with zipfile.ZipFile(leaky_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            with zipfile.ZipFile(zip_path, "r") as src:
                for name in src.namelist():
                    zf.writestr(name, src.read(name))
            zf.writestr("diagnostics/save.eu4", b"SAVE")
        try:
            verify_package(manifest_path, leaky_zip, policy=policy)
        except AssertionError:
            pass
        else:
            raise AssertionError("ZIP containing diagnostics/ was accepted")

        # 4. .bak or nested descriptor.mod inside loader dirs must fail collect_inventory.
        (repo / "common/test.bak").write_text("backup", encoding="utf-8")
        _, _, errs_bak = collect_inventory(repo, policy)
        assert any(".bak" in e for e in errs_bak), errs_bak
        (repo / "common/test.bak").unlink()

        (repo / "common/descriptor.mod").write_text('name="Nested"\n', encoding="utf-8")
        _, _, errs_desc = collect_inventory(repo, policy)
        assert any("descriptor.mod" in e for e in errs_desc), errs_desc


def main() -> None:
    test_policy_matches_observer()
    test_art_provenance_registry()
    included = test_inventory_and_exclusions_unreferenced()
    test_reproducible_build_and_verify()
    test_negative_tamper_and_forbidden_inputs()
    print(f"RELEASE PACKAGE TEST PASS: {len(included)} allowlisted runtime files; "
          f"graphics_inventory, art provenance, reproducible ZIP, and tamper rejections verified.")


if __name__ == "__main__":
    main()
