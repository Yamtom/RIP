"""Static contract for the explicitly provisional paired observer mode."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
runner_path = ROOT / "tests/observer/run_observer.ps1"
runner = runner_path.read_text(encoding="utf-8")
readme = (ROOT / "tests/observer/README.md").read_text(encoding="utf-8")
schema = json.loads((ROOT / "tests/observer/run-manifest.schema.json").read_text(encoding="utf-8"))

assert "[switch]$ProvisionalPair" in runner
assert "[int[]]$ExtraCheckpointYears = @()" in runner
assert "$RequiredCheckpointYears + $ExtraCheckpointYears | Sort-Object -Unique" in runner
assert "requested_checkpoint_years = @($RequiredCheckpointYears)" in runner
assert "if ($ProvisionalPair -and $Smoke)" in runner
assert "if ($ProvisionalPair -and $Seeds.Count -ne 1)" in runner
assert "@('RIP', 'vanilla')" in runner
assert "$plannedStartTag = $(if ($ProvisionalPair) { 'POL' } else { 'KIE' })" in runner
assert '"-start_tag=$plannedStartTag"' in runner
assert "StartTag          = $plannedStartTag" in runner
assert '"-seed=$seed"' in runner
assert "PairId            = $(if ($ProvisionalPair) { \"seed_$seed\" } else { $null })" in runner
assert "Variant           = $variant" in runner
assert "UserDataRoot      = $runUserDataRoot" in runner
assert "ArgumentList     = $plannedRun.Arguments" in runner

vanilla_profile = runner.split("function New-IsolatedVanillaUserDataProfile {", 1)[1]
vanilla_profile = vanilla_profile.split("\n}\n\nfunction New-IsolatedRipUserDataProfile", 1)[0]
assert "Refusing to reuse vanilla user-data profile" in vanilla_profile
assert "Copy-Item -LiteralPath $TemplateSettingsPath" in vanilla_profile
assert '`"enabled_mods`": []' in vanilla_profile
assert "save games" in vanilla_profile and "'logs'" in vanilla_profile

rip_profile = runner.split("function New-IsolatedRipUserDataProfile {", 1)[1]
rip_profile = rip_profile.split("\n}\n\n$RepoRoot", 1)[0]
assert "Refusing to reuse RIP user-data profile" in rip_profile
assert "Copy-Item -LiteralPath $TemplateSettingsPath" in rip_profile
assert "Copy-Item -LiteralPath $TemplateDlcLoadPath" in rip_profile
assert "Copy-Item -LiteralPath $TemplateExternalDescriptorPath" in rip_profile
assert "must enable exactly mod/RIP.mod" in rip_profile
assert "Get-DescriptorValue -DescriptorPath $profileDescriptorPath -Key 'path'" in rip_profile
assert "function Set-DescriptorValue" in runner
assert "Set-DescriptorValue -DescriptorPath $ripDescriptorPath -Key 'path' -Value $snapshotModPath" in runner
assert "$integrityRoot = $(if ($ProvisionalPair) { $sourceEvidence.Root } else { $RepoRoot })" in runner
assert "Join-Path $sourceEvidence.Root 'descriptor.mod'" in runner

assert "'RIP_observer_rip_' + [guid]::NewGuid().ToString('N')" in runner
assert "'RIP_observer_vanilla_' + [guid]::NewGuid().ToString('N')" in runner
assert "$batchPrefix = $(if ($ProvisionalPair) { 'pair' }" in runner
assert "ToString('yyyyMMdd_HHmmssfffZ')" in runner
assert "$commandDestinations = @{ RIP = $RipUserDataRoot }" in runner
assert "$runUserDataRoot = $RipUserDataRoot" in runner
assert "RipUserDataRoot   = $RipUserDataRoot" in runner

vanilla_guard = runner.index("if ($plannedRun.Variant -eq 'vanilla') {", runner.index("$manifest ="))
process_launch = runner.index("$process = Start-Process @launchParameters")
assert vanilla_guard < process_launch
assert "@($vanillaDlcLoad.enabled_mods).Count -ne 0" in runner
assert "Refusing vanilla launch because a RIP descriptor exists" in runner

game_schema = schema["properties"]["game"]["properties"]
assert game_schema["variant"]["enum"] == ["RIP", "vanilla"]
assert game_schema["pair_id"]["type"] == ["string", "null"]
assert game_schema["enabled_mods"]["type"] == "array"
assert game_schema["start_tag"]["type"] == "string"
assert schema["properties"]["provisional"]["type"] == "boolean"
assert "provisional     = [bool]$ProvisionalPair" in runner

assert "-ProvisionalPair -Seeds 1001 -Launch -NoGui -ForceStopAfterCompletion -AllowDirty" in readme
assert "тегом старту `POL`" in readme
assert "не зараховують до офіційної матриці" in readme
assert "Жодного такого запуску цей опис не виконує." in readme
print("PASS: provisional observer pair uses matching seeds and isolated no-mod vanilla profile")
