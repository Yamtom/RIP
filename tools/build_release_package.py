"""Build and verify a reproducible EU4 release ZIP package from allowlisted paths."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "tools/data/release_package_policy.json"
ART_REGISTRY_PATH = ROOT / "tools/data/art_provenance_registry.json"
FIXED_ZIP_TIME = (2020, 1, 1, 0, 0, 0)
REQUIRED_MANIFEST_KEYS = {
    "schema_version",
    "package_format",
    "mod_name",
    "supported_version",
    "remote_file_id",
    "git_head",
    "git_dirty",
    "allowlisted_directories",
    "allowlisted_root_files",
    "excluded_non_runtime_count",
    "excluded_non_runtime_paths",
    "file_count",
    "total_bytes",
    "inventory_fingerprint",
    "graphics_inventory",
    "archive_name",
    "archive_bytes",
    "archive_sha256",
    "files",
}
REQUIRED_GRAPHICS_KEYS = {
    "sprite_reference_count",
    "missing_sprite_references",
    "vanilla_donors",
    "vanilla_gfx_overrides",
    "reserved_engine_resources_count",
    "reserved_engine_resources",
    "sprite_referenced_texture_count",
    "unreferenced_packaged_textures",
    "excluded_gfx_variants_and_sources",
    "source_art_inventory",
}

if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))
from clausewitz_testlib import keyed_blocks, vanilla_root  # noqa: E402


def load_policy(policy_path: Path = POLICY_PATH) -> dict:
    """Load the canonical release package policy JSON."""
    return json.loads(policy_path.read_text(encoding="utf-8"))


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def _image_header_info(path: Path) -> tuple[list[int] | None, str]:
    """Read width/height and format from a DDS or TGA header without Pillow."""
    data = path.read_bytes()
    suffix = path.suffix.lower()
    if suffix == ".tga":
        if len(data) < 18:
            return None, "TGA_INVALID"
        width, height = struct.unpack_from("<HH", data, 12)
        return [width, height], "TGA"
    if suffix == ".dds":
        if len(data) < 128 or data[:4] != b"DDS ":
            return None, "DDS_INVALID"
        fields = struct.unpack("<4s31I", data[:128])
        height, width = fields[3], fields[4]
        fourcc = data[84:88]
        bits = fields[22]
        if fourcc != b"\x00\x00\x00\x00":
            fmt = "DDS_" + fourcc.decode("ascii", errors="replace").strip()
        else:
            fmt = f"DDS_BGRA{bits}"
        return [width, height], fmt
    return None, "UNKNOWN"


def _parse_gfx_sprites(root: Path) -> list[dict]:
    """Extract spriteType and corneredTileSpriteType definitions from interface/**/*.gfx."""
    iface_dir = root / "interface"
    if not iface_dir.is_dir():
        return []
    sprites: list[dict] = []
    for gfx_path in sorted(iface_dir.rglob("*.gfx")):
        rel_gfx = gfx_path.relative_to(root).as_posix()
        text = re.sub(r"#[^\r\n]*", "", gfx_path.read_text(encoding="utf-8-sig", errors="replace"))
        for block_type in ("spriteType", "corneredTileSpriteType"):
            for _, blk in keyed_blocks(text, block_type):
                name_m = re.search(r'\bname\s*=\s*"([^"]+)"', blk)
                tex_m = re.search(r'\btexturefile\s*=\s*"([^"]+)"', blk, re.I)
                if name_m and tex_m:
                    tex = re.sub(r"[\\/]+", "/", tex_m.group(1)).lstrip("/")
                    sprites.append({
                        "sprite_id": name_m.group(1),
                        "block_type": block_type,
                        "gfx_file": rel_gfx,
                        "texture_path": tex,
                    })
    sprites.sort(key=lambda item: (item["gfx_file"], item["sprite_id"], item["texture_path"]))
    return sprites


def _reserved_reason(rel: str, policy: dict) -> str | None:
    if rel in policy.get("reserved_engine_resource_paths", []):
        return "vanilla_engine_override_path"
    for prefix in policy.get("reserved_engine_resource_prefixes", []):
        if rel.startswith(prefix):
            return f"reserved_engine_prefix:{prefix}"
    return None


def build_graphics_inventory(
    root: Path,
    included_files: list[dict],
    excluded_non_runtime: list[str],
    policy: dict,
) -> dict:
    """Build release-manifest metadata for sprites, reserved resources, donors, and source art."""
    packaged_paths = {entry["path"] for entry in included_files}
    packaged_lower = {p.lower(): p for p in packaged_paths}
    vanilla = vanilla_root()
    sprites = _parse_gfx_sprites(root)

    missing_sprite_refs: list[dict] = []
    donors_map: dict[str, dict] = {}
    sprites_by_mod_tex: dict[str, list[str]] = defaultdict(list)

    for sp in sprites:
        tex_lower = sp["texture_path"].lower()
        if tex_lower in packaged_lower:
            mod_rel = packaged_lower[tex_lower]
            sprites_by_mod_tex[mod_rel].append(sp["sprite_id"])
            continue
        if vanilla is None:
            continue
        tex = sp["texture_path"]
        in_vanilla = (vanilla / tex).is_file()
        tga_dds = tex.lower().endswith(".tga") and (vanilla / (tex[:-4] + ".dds")).is_file()
        if in_vanilla or tga_dds:
            donor = donors_map.setdefault(tex, {
                "texture_path": tex,
                "sprites": [],
                "tga_fallback_to_dds": bool(not in_vanilla and tga_dds),
            })
            donor["sprites"].append(sp["sprite_id"])
        else:
            missing_sprite_refs.append({
                "sprite_id": sp["sprite_id"],
                "gfx_file": sp["gfx_file"],
                "texture_path": tex,
            })

    vanilla_donors = []
    for tex in sorted(donors_map):
        row = donors_map[tex]
        row["sprites"] = sorted(set(row["sprites"]))
        vanilla_donors.append(row)

    vanilla_gfx_overrides: list[str] = []
    sprite_referenced_count = 0
    reserved_engine_resources: list[dict] = []
    unreferenced_packaged: list[dict] = []

    for entry in included_files:
        rel = entry["path"]
        if not rel.startswith("gfx/") or Path(rel).suffix.lower() not in (".dds", ".tga"):
            continue
        overrides_vanilla = bool(vanilla is not None and (vanilla / rel).is_file())
        if overrides_vanilla:
            vanilla_gfx_overrides.append(rel)
        dims, fmt = _image_header_info(root / rel)
        sp_list = sorted(set(sprites_by_mod_tex.get(rel, [])))
        reason = _reserved_reason(rel, policy)
        if sp_list:
            sprite_referenced_count += 1
        elif reason is not None:
            reserved_engine_resources.append({
                "path": rel,
                "dimensions": dims,
                "format": fmt,
                "reason": reason,
                "overrides_vanilla": overrides_vanilla,
            })
        else:
            unreferenced_packaged.append({
                "path": rel,
                "dimensions": dims,
                "format": fmt,
                "overrides_vanilla": overrides_vanilla,
            })

    art_src_dir = root / "art_src"
    art_src_files = sorted(p for p in art_src_dir.rglob("*") if p.is_file()) if art_src_dir.is_dir() else []
    art_src_subdirs = sorted({
        p.relative_to(art_src_dir).parts[0]
        for p in art_src_files
        if len(p.relative_to(art_src_dir).parts) > 1
    })
    art_manifest_path = art_src_dir / "art_manifest.json"
    registry_path = root / "tools/data/art_provenance_registry.json"
    registry_count = 0
    registry_rel = None
    if registry_path.is_file():
        registry_rel = "tools/data/art_provenance_registry.json"
        registry_count = len(json.loads(registry_path.read_text(encoding="utf-8")).get("entries", []))

    return {
        "sprite_reference_count": len(sprites),
        "missing_sprite_references": missing_sprite_refs,
        "vanilla_donors": vanilla_donors,
        "vanilla_gfx_overrides": sorted(vanilla_gfx_overrides),
        "reserved_engine_resources_count": len(reserved_engine_resources),
        "reserved_engine_resources": reserved_engine_resources,
        "sprite_referenced_texture_count": sprite_referenced_count,
        "unreferenced_packaged_textures": unreferenced_packaged,
        "excluded_gfx_variants_and_sources": sorted(p for p in excluded_non_runtime if p.startswith("gfx/")),
        "source_art_inventory": {
            "art_src_file_count": len(art_src_files),
            "art_src_total_bytes": sum(p.stat().st_size for p in art_src_files),
            "art_src_subdirectories": art_src_subdirs,
            "art_manifest_path": "art_src/art_manifest.json" if art_manifest_path.is_file() else None,
            "provenance_registry_path": registry_rel,
            "provenance_entry_count": registry_count,
        },
    }


def _parse_descriptor(descriptor_path: Path) -> tuple[dict[str, str | None], list[str]]:
    errors: list[str] = []
    meta: dict[str, str | None] = {
        "mod_name": None,
        "supported_version": None,
        "remote_file_id": None,
    }
    if not descriptor_path.is_file():
        return meta, ["Missing root descriptor.mod"]
    raw = descriptor_path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("descriptor.mod must be UTF-8 without BOM")
    text = raw.decode("utf-8")
    for field, key in (
        ("name", "mod_name"),
        ("supported_version", "supported_version"),
        ("remote_file_id", "remote_file_id"),
    ):
        match = re.search(rf'(?m)^{field}="([^"]+)"\s*$', text)
        if match:
            meta[key] = match.group(1)
    if not meta["mod_name"]:
        errors.append("descriptor.mod is missing name=")
    if not meta["supported_version"]:
        errors.append("descriptor.mod is missing supported_version=")
    pic_match = re.search(r'(?m)^picture="([^"]+)"\s*$', text)
    if not pic_match or pic_match.group(1) != "thumbnail.png":
        errors.append('descriptor.mod must declare picture="thumbnail.png"')
    return meta, errors


def _git_metadata(root: Path) -> tuple[str | None, bool | None, list[str]]:
    if not (root / ".git").exists():
        return None, None, []
    errors: list[str] = []
    head = None
    dirty = None
    res_head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if res_head.returncode == 0:
        head = res_head.stdout.strip()
    res_status = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain=v1", "--untracked-files=all"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if res_status.returncode == 0:
        dirty = bool(res_status.stdout.strip())
    res_stage = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--stage"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if res_stage.returncode == 0:
        for line in res_stage.stdout.splitlines():
            if line.startswith("160000 "):
                errors.append(f"Forbidden gitlink/submodule entry (mode 160000): {line}")
    return head, dirty, errors


def _is_excluded_non_runtime(rel: str, policy: dict) -> bool:
    parts = rel.split("/")
    name = parts[-1]
    suffix = Path(name).suffix.lower()
    if name in policy["excluded_filenames"]:
        return True
    non_bak_excluded_exts = set(policy["excluded_non_runtime_extensions"]) - {".bak"}
    if suffix in non_bak_excluded_exts:
        return True
    if parts[0] == "gfx":
        if any(seg in policy["excluded_gfx_dir_names"] for seg in parts[1:-1]):
            return True
        if suffix in policy["excluded_gfx_extensions"]:
            return True
    return False


def collect_inventory(root: Path, policy: dict | None = None) -> tuple[list[dict], list[str], list[str]]:
    """Collect runtime files and non-runtime exclusions from allowlisted paths."""
    if policy is None:
        policy = load_policy()
    included_files: list[dict] = []
    excluded_non_runtime: list[str] = []
    errors: list[str] = []

    _, desc_errors = _parse_descriptor(root / "descriptor.mod")
    errors.extend(desc_errors)
    if not (root / "thumbnail.png").is_file():
        errors.append("Missing root thumbnail.png")
    _, _, git_errors = _git_metadata(root)
    errors.extend(git_errors)

    forbidden_nested = set(policy["forbidden_nested_filenames"])
    candidate_paths: list[Path] = []
    for dirname in policy["included_directories"]:
        dirpath = root / dirname
        if not dirpath.is_dir():
            continue
        for item in dirpath.rglob("*"):
            rel_parts = item.relative_to(root).parts
            if any(part in forbidden_nested for part in rel_parts):
                errors.append(f"Forbidden nested path in allowlist: {'/'.join(rel_parts)}")
                continue
            if item.is_file():
                candidate_paths.append(item)

    for filename in policy["included_root_files"]:
        filepath = root / filename
        if filepath.is_file():
            candidate_paths.append(filepath)

    seen_rel: set[str] = set()
    for path in sorted(candidate_paths, key=lambda p: p.relative_to(root).as_posix()):
        rel = path.relative_to(root).as_posix()
        if rel in seen_rel:
            continue
        seen_rel.add(rel)
        if path.suffix.lower() == ".bak":
            errors.append(f"Forbidden .bak file in allowlisted loader directory: {rel}")
            continue
        if rel not in policy["included_root_files"] and _is_excluded_non_runtime(rel, policy):
            excluded_non_runtime.append(rel)
            continue
        included_files.append({
            "path": rel,
            "length": path.stat().st_size,
            "sha256": _sha256_file(path),
        })

    included_files.sort(key=lambda item: item["path"])
    excluded_non_runtime.sort()
    return included_files, excluded_non_runtime, errors


def inventory_fingerprint(files: list[dict]) -> str:
    """Compute a deterministic SHA-256 fingerprint over sorted file entries."""
    lines = "".join(
        f"{entry['sha256']} {entry['length']} {entry['path']}\n"
        for entry in sorted(files, key=lambda item: item["path"])
    )
    return _sha256_bytes(lines.encode("utf-8"))


def build_package(
    root: Path,
    output_dir: Path,
    package_name: str = "RIP_release",
    policy: dict | None = None,
) -> dict:
    """Build a deterministic EU4 release ZIP and SHA-256 manifest from a clean staging directory."""
    import tempfile

    if policy is None:
        policy = load_policy()
    included_files, excluded_non_runtime, errors = collect_inventory(root, policy)
    if errors:
        raise ValueError("Pre-publication checks failed:\n- " + "\n- ".join(errors))

    graphics_inv = build_graphics_inventory(root, included_files, excluded_non_runtime, policy)
    if graphics_inv["missing_sprite_references"]:
        raise ValueError(
            "Missing sprite texture references:\n- "
            + "\n- ".join(f"{r['sprite_id']} -> {r['texture_path']}" for r in graphics_inv["missing_sprite_references"])
        )

    desc_meta, _ = _parse_descriptor(root / "descriptor.mod")
    git_head, git_dirty, _ = _git_metadata(root)

    output_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"{package_name}.zip"
    zip_path = output_dir / archive_name
    manifest_path = output_dir / f"{package_name}.manifest.json"

    with tempfile.TemporaryDirectory(prefix="rip_stage_") as tmp:
        stage_path = Path(tmp) / "stage"
        stage_release(root, stage_path, policy=policy, rewrite_descriptor_path=False)
        for forbidden in policy.get("forbidden_top_level", []):
            if (stage_path / forbidden).exists():
                raise ValueError(f"Forbidden top-level directory leaked into staging dir: {forbidden}")
        with zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for entry in included_files:
                rel = entry["path"]
                data = (stage_path / rel).read_bytes()
                zi = zipfile.ZipInfo(filename=rel, date_time=FIXED_ZIP_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.create_system = 3
                zi.external_attr = 0o644 << 16
                zf.writestr(zi, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)

    manifest = {
        "schema_version": 2,
        "package_format": "eu4-mod-zip",
        "mod_name": desc_meta["mod_name"],
        "supported_version": desc_meta["supported_version"],
        "remote_file_id": desc_meta["remote_file_id"],
        "git_head": git_head,
        "git_dirty": git_dirty,
        "allowlisted_directories": list(policy["included_directories"]),
        "allowlisted_root_files": list(policy["included_root_files"]),
        "excluded_non_runtime_count": len(excluded_non_runtime),
        "excluded_non_runtime_paths": excluded_non_runtime,
        "file_count": len(included_files),
        "total_bytes": sum(entry["length"] for entry in included_files),
        "inventory_fingerprint": inventory_fingerprint(included_files),
        "graphics_inventory": graphics_inv,
        "archive_name": archive_name,
        "archive_bytes": zip_path.stat().st_size,
        "archive_sha256": _sha256_file(zip_path),
        "files": included_files,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def stage_release(
    root: Path,
    stage_dir: Path,
    *,
    policy: dict | None = None,
    rewrite_descriptor_path: bool = True,
) -> dict:
    """Populate a clean, launcher-ready EU4 staging directory from allowlisted runtime files."""
    if policy is None:
        policy = load_policy()
    resolved_root = root.resolve()
    resolved_stage = stage_dir.resolve()
    if resolved_stage == resolved_root or resolved_stage in resolved_root.parents:
        raise ValueError(f"Refusing to stage into mod root or its parent: {resolved_stage}")
    for runtime_dir in policy["included_directories"]:
        protected = (resolved_root / runtime_dir).resolve()
        if resolved_stage == protected or protected in resolved_stage.parents:
            raise ValueError(f"Refusing to stage inside runtime directory: {resolved_stage}")

    included_files, _, errors = collect_inventory(root, policy)
    if errors:
        raise ValueError("Pre-publication checks failed:\n- " + "\n- ".join(errors))
    graphics_inv = build_graphics_inventory(root, included_files, [], policy)
    if graphics_inv["missing_sprite_references"]:
        raise ValueError(
            "Missing sprite texture references:\n- "
            + "\n- ".join(f"{r['sprite_id']} -> {r['texture_path']}" for r in graphics_inv["missing_sprite_references"])
        )

    if resolved_stage.exists():
        shutil.rmtree(resolved_stage)
    resolved_stage.mkdir(parents=True, exist_ok=True)

    for entry in included_files:
        rel = entry["path"]
        src = root / rel
        dst = resolved_stage / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if rel == "descriptor.mod" and rewrite_descriptor_path:
            text = src.read_text(encoding="utf-8")
            stage_posix = resolved_stage.as_posix()
            if re.search(r'(?m)^path\s*=\s*"[^"]*"', text):
                text = re.sub(r'(?m)^path\s*=\s*"[^"]*"', lambda _: f'path="{stage_posix}"', text, count=1)
            else:
                text = text.rstrip("\r\n") + f'\npath="{stage_posix}"\n'
            dst.write_bytes(text.encode("utf-8"))
        else:
            shutil.copy2(src, dst)

    return {
        "stage_dir": str(resolved_stage),
        "file_count": len(included_files),
        "total_bytes": sum(entry["length"] for entry in included_files),
        "inventory_fingerprint": inventory_fingerprint(included_files),
    }


def verify_package(
    manifest_path: Path,
    zip_path: Path,
    root: Path | None = None,
    check_workspace: bool = False,
    policy: dict | None = None,
) -> None:
    """Verify a release ZIP against its manifest and the release package policy."""
    if policy is None:
        policy = load_policy()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    missing_keys = REQUIRED_MANIFEST_KEYS - set(manifest)
    assert not missing_keys, f"Manifest missing keys: {sorted(missing_keys)}"
    assert manifest["schema_version"] == 2, f"Unsupported schema_version: {manifest['schema_version']}"
    assert manifest["package_format"] == "eu4-mod-zip", f"Unexpected package_format: {manifest['package_format']}"

    graphics_inv = manifest["graphics_inventory"]
    assert isinstance(graphics_inv, dict), "graphics_inventory must be a JSON object"
    missing_gfx_keys = REQUIRED_GRAPHICS_KEYS - set(graphics_inv)
    assert not missing_gfx_keys, f"graphics_inventory missing keys: {sorted(missing_gfx_keys)}"
    assert graphics_inv["missing_sprite_references"] == [], (
        f"Manifest records missing sprite references: {graphics_inv['missing_sprite_references']}"
    )

    actual_zip_bytes = zip_path.stat().st_size
    actual_zip_sha = _sha256_file(zip_path)
    assert actual_zip_bytes == manifest["archive_bytes"], (
        f"Archive size mismatch: {actual_zip_bytes} != {manifest['archive_bytes']}"
    )
    assert actual_zip_sha == manifest["archive_sha256"], (
        f"Archive SHA-256 mismatch: {actual_zip_sha} != {manifest['archive_sha256']}"
    )

    allowed_dirs = set(policy["included_directories"])
    allowed_root_files = set(policy["included_root_files"])
    forbidden_top = set(policy["forbidden_top_level"])
    forbidden_nested = set(policy["forbidden_nested_filenames"])

    manifest_files = manifest["files"]
    manifest_by_path = {entry["path"]: entry for entry in manifest_files}
    assert len(manifest_by_path) == len(manifest_files), "Duplicate paths in manifest"
    assert manifest["file_count"] == len(manifest_files), "file_count mismatch in manifest"
    assert manifest["total_bytes"] == sum(e["length"] for e in manifest_files), "total_bytes mismatch in manifest"
    recomputed_fp = inventory_fingerprint(manifest_files)
    assert manifest["inventory_fingerprint"] == recomputed_fp, (
        f"inventory_fingerprint mismatch: {manifest['inventory_fingerprint']} != {recomputed_fp}"
    )

    with zipfile.ZipFile(zip_path, mode="r") as zf:
        zip_names = zf.namelist()
        assert len(zip_names) == len(set(zip_names)), "Duplicate entries in ZIP archive"
        for name in zip_names:
            assert not name.startswith("/"), f"Leading slash in ZIP entry: {name}"
            assert "\\" not in name, f"Backslash in ZIP entry: {name}"
            parts = name.split("/")
            assert ".." not in parts and "." not in parts, f"Unsafe path segment in ZIP entry: {name}"
            top = parts[0]
            assert top not in forbidden_top, f"Forbidden top-level directory in ZIP: {name}"
            if len(parts) == 1:
                assert top in allowed_root_files, f"Unexpected root file in ZIP: {name}"
            else:
                assert top in allowed_dirs, f"Non-allowlisted directory in ZIP: {name}"
                assert not any(seg in forbidden_nested for seg in parts[1:]), (
                    f"Forbidden nested filename in ZIP: {name}"
                )
                assert not _is_excluded_non_runtime(name, policy), (
                    f"Non-runtime author/doc file leaked into ZIP: {name}"
                )
            assert not name.lower().endswith(".bak"), f"Backup file leaked into ZIP: {name}"

        assert set(zip_names) == set(manifest_by_path), (
            f"ZIP vs manifest path mismatch: extra={sorted(set(zip_names) - set(manifest_by_path))[:5]}, "
            f"missing={sorted(set(manifest_by_path) - set(zip_names))[:5]}"
        )
        for entry in manifest_files:
            data = zf.read(entry["path"])
            assert len(data) == entry["length"], f"Length mismatch for {entry['path']}"
            assert _sha256_bytes(data) == entry["sha256"], f"SHA-256 mismatch for {entry['path']}"

    if check_workspace:
        assert root is not None, "root is required when check_workspace=True"
        ws_files, ws_excluded, ws_errors = collect_inventory(root, policy)
        assert not ws_errors, f"Workspace validation failed: {ws_errors}"
        assert ws_files == sorted(manifest_files, key=lambda e: e["path"]), "Workspace files differ from manifest"
        assert inventory_fingerprint(ws_files) == manifest["inventory_fingerprint"], (
            "Workspace fingerprint differs from manifest"
        )
        assert ws_excluded == manifest["excluded_non_runtime_paths"], (
            "Workspace excluded_non_runtime_paths differ from manifest"
        )
        ws_gfx = build_graphics_inventory(root, ws_files, ws_excluded, policy)
        assert ws_gfx == graphics_inv, "Workspace graphics_inventory differs from manifest"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build and verify reproducible RIP release packages.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs/release",
                        help="Output directory for ZIP and manifest (default: outputs/release)")
    parser.add_argument("--name", default="RIP_release", help="Base name for ZIP and manifest")
    parser.add_argument("--check", action="store_true",
                        help="Validate allowlist and inventory rules without writing files")
    parser.add_argument("--verify", type=Path, metavar="MANIFEST",
                        help="Verify an existing manifest JSON instead of building")
    parser.add_argument("--zip", type=Path, metavar="ZIP_PATH",
                        help="ZIP archive to verify alongside --verify")
    parser.add_argument("--check-workspace", action="store_true",
                        help="When verifying, also require exact match against the current workspace")
    parser.add_argument("--stage-dir", type=Path, metavar="DIR",
                        help="Populate a clean launcher/Workshop staging directory with allowlisted runtime files")
    args = parser.parse_args()

    policy = load_policy()
    if args.stage_dir:
        staged = stage_release(ROOT, args.stage_dir, policy=policy)
        total_mib = staged["total_bytes"] / 1048576
        print(f"RELEASE STAGE PASS: {staged['file_count']} files ({total_mib:.2f} MiB) -> "
              f"{staged['stage_dir']} (fingerprint={staged['inventory_fingerprint'][:16]}...)")
        return
    if args.verify:
        zip_path = args.zip
        if zip_path is None:
            manifest_data = json.loads(args.verify.read_text(encoding="utf-8"))
            zip_path = args.verify.parent / manifest_data["archive_name"]
        verify_package(args.verify, zip_path, root=ROOT, check_workspace=args.check_workspace, policy=policy)
        print(f"RELEASE VERIFY PASS: {zip_path.name} matches {args.verify.name}.")
        return

    if args.check:
        included, excluded, errors = collect_inventory(ROOT, policy)
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            raise SystemExit(1)
        gfx_inv = build_graphics_inventory(ROOT, included, excluded, policy)
        if gfx_inv["missing_sprite_references"]:
            for miss in gfx_inv["missing_sprite_references"]:
                print(f"ERROR: missing sprite ref {miss['sprite_id']} -> {miss['texture_path']}", file=sys.stderr)
            raise SystemExit(1)
        fp = inventory_fingerprint(included)
        total_mib = sum(e["length"] for e in included) / 1048576
        print(f"RELEASE CHECK PASS: {len(included)} runtime files ({total_mib:.2f} MiB), "
              f"{len(excluded)} non-runtime exclusions, "
              f"{gfx_inv['sprite_reference_count']} sprites, "
              f"{len(gfx_inv['vanilla_donors'])} vanilla donors, "
              f"fingerprint={fp[:16]}...")
        return

    manifest = build_package(ROOT, args.output_dir, package_name=args.name, policy=policy)
    manifest_path = args.output_dir / f"{args.name}.manifest.json"
    zip_path = args.output_dir / f"{args.name}.zip"
    verify_package(manifest_path, zip_path, root=ROOT, check_workspace=True, policy=policy)
    print(f"RELEASE PACKAGE PASS: {manifest['file_count']} files -> {zip_path} "
          f"({manifest['archive_bytes']} bytes, sha256={manifest['archive_sha256'][:16]}..., "
          f"fingerprint={manifest['inventory_fingerprint'][:16]}...)")


if __name__ == "__main__":
    main()
