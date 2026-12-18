#requires -Version 5.1

[CmdletBinding()]
param(
    [switch]$Launch,

    [switch]$Smoke,

    [switch]$ProvisionalPair,

    [int[]]$Seeds = (1001..1010),
    [int[]]$ExtraCheckpointYears = @(),

    [string]$GameExe = 'D:\Programs Files(x86)\Steam\steamapps\common\Europa Universalis IV\eu4.exe',

    [string]$UserDataRoot = '',

    [string]$OutputRoot = '',

    [ValidateSet('AutoRun', 'ManualConsole')]
    [string]$BootstrapMode = 'AutoRun',

    [switch]$NoGui,

    [ValidateRange(5, 60)]
    [int]$PollSeconds = 10,

    [ValidateRange(1, 1440)]
    [int]$TimeoutMinutes = 180,

    [switch]$AllowDirty,

    [switch]$ForceStopAfterCompletion
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$CommandFileVirtualPath = $(
    if ($Smoke) { 'tests/observer/commands/smoke_setup.txt' }
    else { 'tests/observer/commands/setup.txt' }
)
$TargetYear = $(if ($Smoke) { 1446 } else { 1650 })
$RequiredCheckpointYears = $(if ($Smoke) { @(1446) } else { @(1464, 1500, 1550, 1600, 1650) })
if (@($ExtraCheckpointYears | Where-Object { $_ -lt 1445 -or $_ -gt $TargetYear }).Count -gt 0) {
    throw "ExtraCheckpointYears must be between 1445 and $TargetYear."
}
$RequiredCheckpointYears = @($RequiredCheckpointYears + $ExtraCheckpointYears | Sort-Object -Unique)

function Get-NormalizedPath {
    param([Parameter(Mandatory = $true)][string]$Path)

    return [System.IO.Path]::GetFullPath($Path).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar,
        [System.IO.Path]::AltDirectorySeparatorChar
    )
}

function Assert-OutputRootIsSafe {
    param(
        [Parameter(Mandatory = $true)][string]$RepositoryRoot,
        [Parameter(Mandatory = $true)][string]$CandidateRoot
    )

    $repo = Get-NormalizedPath -Path $RepositoryRoot
    $candidate = Get-NormalizedPath -Path $CandidateRoot
    $repoPrefix = $repo + [System.IO.Path]::DirectorySeparatorChar

    if ($candidate.Equals($repo, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw 'OutputRoot must be a child directory, not the repository root itself.'
    }

    if (-not $candidate.StartsWith($repoPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Unsafe OutputRoot outside repository: $candidate"
    }

    return $candidate
}

function Get-GitState {
    param([Parameter(Mandatory = $true)][string]$RepositoryRoot)

    $git = Get-Command git -ErrorAction SilentlyContinue
    if (-not $git) {
        throw 'git is required to record the exact tested revision.'
    }

    $headLines = @(& git -C $RepositoryRoot rev-parse HEAD 2>&1)
    if ($LASTEXITCODE -ne 0) {
        throw "Unable to read Git HEAD: $($headLines -join [Environment]::NewLine)"
    }

    $statusLines = @(& git -C $RepositoryRoot status --porcelain=v1 --untracked-files=all 2>&1)
    if ($LASTEXITCODE -ne 0) {
        throw "Unable to read Git status: $($statusLines -join [Environment]::NewLine)"
    }

    return [pscustomobject]@{
        Head        = ([string]$headLines[0]).Trim()
        Dirty       = ($statusLines.Count -gt 0)
        StatusLines = @($statusLines | ForEach-Object { [string]$_ })
    }
}

function Get-DescriptorValue {
    param(
        [Parameter(Mandatory = $true)][string]$DescriptorPath,
        [Parameter(Mandatory = $true)][string]$Key
    )

    $content = Get-Content -LiteralPath $DescriptorPath -Raw
    $pattern = '(?m)^' + [regex]::Escape($Key) + '="([^"]+)"\s*$'
    $match = [regex]::Match($content, $pattern)
    if (-not $match.Success) {
        throw "Missing $Key in descriptor: $DescriptorPath"
    }

    return $match.Groups[1].Value
}

function Set-DescriptorValue {
    param(
        [Parameter(Mandatory = $true)][string]$DescriptorPath,
        [Parameter(Mandatory = $true)][string]$Key,
        [Parameter(Mandatory = $true)][string]$Value
    )

    $content = Get-Content -LiteralPath $DescriptorPath -Raw
    $pattern = '(?m)^' + [regex]::Escape($Key) + '="[^"]+"(?=\r?$)'
    $matches = [regex]::Matches($content, $pattern)
    if ($matches.Count -ne 1) {
        throw "Expected exactly one $Key entry in descriptor: $DescriptorPath"
    }

    $replacement = '{0}="{1}"' -f $Key, $Value
    $content = [regex]::Replace(
        $content,
        $pattern,
        [System.Text.RegularExpressions.MatchEvaluator]{ param($match) $replacement },
        1
    )
    $utf8NoBom = [System.Text.UTF8Encoding]::new($false)
    [System.IO.File]::WriteAllText($DescriptorPath, $content, $utf8NoBom)
}

function Write-JsonFile {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)]$Value
    )

    $json = $Value | ConvertTo-Json -Depth 10
    $encoding = [System.Text.UTF8Encoding]::new($false)
    [System.IO.File]::WriteAllText($Path, $json + [Environment]::NewLine, $encoding)
}

function Get-SourceFiles {
    param([Parameter(Mandatory = $true)][string]$RepositoryRoot)

    $includedDirectories = @(
        'common',
        'customizable_localization',
        'decisions',
        'events',
        'gfx',
        'history',
        'interface',
        'localisation',
        'map',
        'missions',
        'music',
        'sound'
    )
    $includedFiles = @('descriptor.mod', 'thumbnail.png')
    $files = @()
    foreach ($directoryName in $includedDirectories) {
        $directory = Join-Path $RepositoryRoot $directoryName
        if (Test-Path -LiteralPath $directory -PathType Container) {
            $files += @(Get-ChildItem -LiteralPath $directory -Recurse -File -Force)
        }
    }
    foreach ($fileName in $includedFiles) {
        $file = Join-Path $RepositoryRoot $fileName
        if (Test-Path -LiteralPath $file -PathType Leaf) {
            $files += Get-Item -LiteralPath $file
        }
    }
    return @($files | Sort-Object FullName)
}

function Get-SourceInventory {
    param([Parameter(Mandatory = $true)][string]$RepositoryRoot)

    $rootPrefixLength = $RepositoryRoot.Length + 1
    $inventory = @()
    foreach ($file in Get-SourceFiles -RepositoryRoot $RepositoryRoot) {
        $inventory += [pscustomobject]@{
            path   = $file.FullName.Substring($rootPrefixLength).Replace('\', '/')
            length = $file.Length
            sha256 = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
        }
    }
    return $inventory
}

function Get-InventoryFingerprint {
    param([Parameter(Mandatory = $true)][object[]]$Inventory)

    $lines = @($Inventory | ForEach-Object {
        '{0} {1} {2}' -f $_.sha256, $_.length, $_.path
    })
    $bytes = [System.Text.Encoding]::UTF8.GetBytes(($lines -join "`n") + "`n")
    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString($hasher.ComputeHash($bytes))).Replace('-', '')
    }
    finally {
        $hasher.Dispose()
    }
}

function New-SourceSnapshot {
    param(
        [Parameter(Mandatory = $true)][string]$RepositoryRoot,
        [Parameter(Mandatory = $true)][string]$SnapshotRoot,
        [Parameter(Mandatory = $true)][string]$InventoryPath
    )

    if (Test-Path -LiteralPath $SnapshotRoot) {
        throw "Refusing to reuse source snapshot directory: $SnapshotRoot"
    }
    New-Item -ItemType Directory -Path $SnapshotRoot | Out-Null

    $inventory = @(Get-SourceInventory -RepositoryRoot $RepositoryRoot)
    foreach ($item in $inventory) {
        $source = Join-Path $RepositoryRoot ($item.path -replace '/', '\')
        $destination = Join-Path $SnapshotRoot ($item.path -replace '/', '\')
        $destinationParent = Split-Path -Parent $destination
        if (-not (Test-Path -LiteralPath $destinationParent -PathType Container)) {
            New-Item -ItemType Directory -Path $destinationParent -Force | Out-Null
        }
        Copy-Item -LiteralPath $source -Destination $destination
    }
    Write-JsonFile -Path $InventoryPath -Value ([pscustomobject]@{
        generated_at_utc = [DateTime]::UtcNow.ToString('o')
        files            = $inventory
    })

    return [pscustomobject]@{
        Root        = $SnapshotRoot
        Inventory   = $InventoryPath
        Fingerprint = Get-InventoryFingerprint -Inventory $inventory
        FileCount   = $inventory.Count
    }
}

function Get-Eu4SaveMetadata {
    param([Parameter(Mandatory = $true)][string]$Path)

    try {
        $stream = [System.IO.File]::Open(
            $Path,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::ReadWrite
        )
        try {
            $reader = [System.IO.StreamReader]::new($stream)
            try {
                $firstLine = $reader.ReadLine()
                if ($firstLine -ne 'EU4txt') {
                    return $null
                }

                for ($lineNumber = 0; $lineNumber -lt 120 -and -not $reader.EndOfStream; $lineNumber++) {
                    $line = $reader.ReadLine()
                    $match = [regex]::Match($line, '^date=(\d+)\.(\d+)\.(\d+)$')
                    if ($match.Success) {
                        $year = [int]$match.Groups[1].Value
                        $month = [int]$match.Groups[2].Value
                        $day = [int]$match.Groups[3].Value
                        return [pscustomobject]@{
                            Path     = $Path
                            Name     = [System.IO.Path]::GetFileName($Path)
                            DateText = "$year.$month.$day"
                            Year     = $year
                            SortKey  = (($year * 10000) + ($month * 100) + $day)
                        }
                    }
                }
            }
            finally {
                $reader.Dispose()
            }
        }
        finally {
            $stream.Dispose()
        }
    }
    catch [System.IO.IOException] {
        return $null
    }

    return $null
}

function Wait-FileStable {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [ValidateRange(5, 120)][int]$TimeoutSeconds = 60
    )

    $deadline = [DateTime]::UtcNow.AddSeconds($TimeoutSeconds)
    $previousSignature = $null
    $stableObservations = 0

    while ([DateTime]::UtcNow -lt $deadline) {
        try {
            $file = Get-Item -LiteralPath $Path
            $signature = '{0}:{1}' -f $file.Length, $file.LastWriteTimeUtc.Ticks
            if ($file.Length -gt 0 -and $signature -eq $previousSignature) {
                $stableObservations++
                if ($stableObservations -ge 2) {
                    return
                }
            }
            else {
                $stableObservations = 0
                $previousSignature = $signature
            }
        }
        catch [System.IO.IOException] {
            $stableObservations = 0
        }

        Start-Sleep -Seconds 2
    }

    throw "Save file did not become stable within $TimeoutSeconds seconds: $Path"
}

function Get-FreshRunSaves {
    param(
        [Parameter(Mandatory = $true)][string]$SaveDirectory,
        [Parameter(Mandatory = $true)][datetime]$RunStartedUtc
    )

    $cutoff = $RunStartedUtc.AddSeconds(-2)
    $results = @()

    foreach ($file in Get-ChildItem -LiteralPath $SaveDirectory -File -Filter '*.eu4') {
        if ($file.LastWriteTimeUtc -lt $cutoff) {
            continue
        }
        $metadata = Get-Eu4SaveMetadata -Path $file.FullName
        if ($null -ne $metadata) {
            $results += $metadata
        }
    }

    return @($results | Sort-Object SortKey, Name)
}

function Copy-FreshArtifacts {
    param(
        [Parameter(Mandatory = $true)][string]$RunDirectory,
        [Parameter(Mandatory = $true)][string]$SaveDirectory,
        [Parameter(Mandatory = $true)][string]$LogDirectory,
        [Parameter(Mandatory = $true)][datetime]$RunStartedUtc,
        [Parameter(Mandatory = $true)][AllowEmptyCollection()][object[]]$CheckpointSaves,
        [Parameter(Mandatory = $true)][AllowEmptyCollection()][string[]]$ConfigurationFiles
    )

    $saveArchive = Join-Path $RunDirectory 'saves'
    $logArchive = Join-Path $RunDirectory 'logs'
    $configArchive = Join-Path $RunDirectory 'configuration'
    foreach ($directory in @($saveArchive, $logArchive, $configArchive)) {
        if (-not (Test-Path -LiteralPath $directory)) {
            New-Item -ItemType Directory -Path $directory | Out-Null
        }
    }

    $archivedSaves = @()
    foreach ($save in $CheckpointSaves) {
        $destination = Join-Path $saveArchive $save.Name
        Copy-Item -LiteralPath $save.Path -Destination $destination
        $archivedSaves += $destination
    }

    $archivedLogs = @()
    $logCutoff = $RunStartedUtc.AddSeconds(-5)
    foreach ($log in Get-ChildItem -LiteralPath $LogDirectory -File) {
        if ($log.LastWriteTimeUtc -lt $logCutoff) {
            continue
        }
        if ($log.Extension -notin @('.log', '.csv', '.xml')) {
            continue
        }

        $destination = Join-Path $logArchive $log.Name
        Copy-Item -LiteralPath $log.FullName -Destination $destination
        $archivedLogs += $destination
    }

    $archivedConfiguration = @()
    foreach ($configurationFile in $ConfigurationFiles) {
        if (-not (Test-Path -LiteralPath $configurationFile -PathType Leaf)) {
            continue
        }
        $destination = Join-Path $configArchive ([System.IO.Path]::GetFileName($configurationFile))
        Copy-Item -LiteralPath $configurationFile -Destination $destination
        $archivedConfiguration += $destination
    }

    return [pscustomobject]@{
        Saves        = @($archivedSaves)
        Logs         = @($archivedLogs)
        Configuration = @($archivedConfiguration)
    }
}

function New-ObserverCommandBundle {
    param(
        [Parameter(Mandatory = $true)][string]$SourceDirectory,
        [Parameter(Mandatory = $true)][string]$DestinationDirectory,
        [Parameter(Mandatory = $true)][string]$BundlePrefix,
        [switch]$DisableGui
    )

    if (-not (Test-Path -LiteralPath $DestinationDirectory -PathType Container)) {
        throw "Observer command destination does not exist: $DestinationDirectory"
    }

    $sourceFiles = @(Get-ChildItem -LiteralPath $SourceDirectory -File -Filter '*.txt')
    $runtimePaths = @{}
    foreach ($sourceFile in $sourceFiles) {
        $runtimeName = $BundlePrefix + '_' + $sourceFile.Name
        $runtimePath = Join-Path $DestinationDirectory $runtimeName
        if (Test-Path -LiteralPath $runtimePath) {
            throw "Refusing to overwrite observer command file: $runtimePath"
        }
        $runtimePaths[$sourceFile.Name] = $runtimePath
    }

    $encoding = [System.Text.UTF8Encoding]::new($false)
    foreach ($sourceFile in $sourceFiles) {
        $content = Get-Content -LiteralPath $sourceFile.FullName -Raw
        foreach ($referencedFile in $sourceFiles) {
            $sourceReference = 'tests/observer/commands/' + $referencedFile.Name
            $runtimeReference = [System.IO.Path]::GetFileName($runtimePaths[$referencedFile.Name])
            $content = $content.Replace($sourceReference, $runtimeReference)
        }
        if ($DisableGui -and $sourceFile.Name -in @('setup.txt', 'smoke_setup.txt')) {
            $content = [regex]::Replace(
                $content,
                '(?m)^speed 5\s*$',
                'debug_nogui' + [Environment]::NewLine + 'speed 5'
            )
        }
        [System.IO.File]::WriteAllText($runtimePaths[$sourceFile.Name], $content, $encoding)
    }

    return [pscustomobject]@{
        Files = @($runtimePaths.Values | Sort-Object)
    }
}

function New-IsolatedVanillaUserDataProfile {
    param(
        [Parameter(Mandatory = $true)][string]$ProfileRoot,
        [Parameter(Mandatory = $true)][string]$TemplateSettingsPath
    )

    if (Test-Path -LiteralPath $ProfileRoot) {
        throw "Refusing to reuse vanilla user-data profile: $ProfileRoot"
    }

    New-Item -ItemType Directory -Path $ProfileRoot | Out-Null
    Copy-Item -LiteralPath $TemplateSettingsPath -Destination (Join-Path $ProfileRoot 'settings.txt')
    $utf8NoBom = [System.Text.UTF8Encoding]::new($false)
    [System.IO.File]::WriteAllText(
        (Join-Path $ProfileRoot 'dlc_load.json'),
        "{`n  `"enabled_mods`": []`n}`n",
        $utf8NoBom
    )
    foreach ($directoryName in @('save games', 'logs')) {
        New-Item -ItemType Directory -Path (Join-Path $ProfileRoot $directoryName) | Out-Null
    }

    $profileDlcLoad = Get-Content -LiteralPath (Join-Path $ProfileRoot 'dlc_load.json') -Raw | ConvertFrom-Json
    if (@($profileDlcLoad.enabled_mods).Count -ne 0) {
        throw "The isolated vanilla profile unexpectedly enables mods: $ProfileRoot"
    }

    return $ProfileRoot
}

function New-IsolatedRipUserDataProfile {
    param(
        [Parameter(Mandatory = $true)][string]$ProfileRoot,
        [Parameter(Mandatory = $true)][string]$TemplateSettingsPath,
        [Parameter(Mandatory = $true)][string]$TemplateDlcLoadPath,
        [Parameter(Mandatory = $true)][string]$TemplateExternalDescriptorPath,
        [Parameter(Mandatory = $true)][string]$RepositoryRoot
    )

    if (Test-Path -LiteralPath $ProfileRoot) {
        throw "Refusing to reuse RIP user-data profile: $ProfileRoot"
    }

    New-Item -ItemType Directory -Path $ProfileRoot | Out-Null
    Copy-Item -LiteralPath $TemplateSettingsPath -Destination (Join-Path $ProfileRoot 'settings.txt')
    Copy-Item -LiteralPath $TemplateDlcLoadPath -Destination (Join-Path $ProfileRoot 'dlc_load.json')
    $profileModDirectory = Join-Path $ProfileRoot 'mod'
    New-Item -ItemType Directory -Path $profileModDirectory | Out-Null
    $profileDescriptorPath = Join-Path $profileModDirectory 'RIP.mod'
    Copy-Item -LiteralPath $TemplateExternalDescriptorPath -Destination $profileDescriptorPath
    foreach ($directoryName in @('save games', 'logs')) {
        New-Item -ItemType Directory -Path (Join-Path $ProfileRoot $directoryName) | Out-Null
    }

    $profileDlcLoad = Get-Content -LiteralPath (Join-Path $ProfileRoot 'dlc_load.json') -Raw | ConvertFrom-Json
    $profileEnabledMods = @($profileDlcLoad.enabled_mods)
    if ($profileEnabledMods.Count -ne 1 -or [string]$profileEnabledMods[0] -ne 'mod/RIP.mod') {
        throw "The isolated RIP profile must enable exactly mod/RIP.mod: $ProfileRoot"
    }

    $profileModPath = Get-DescriptorValue -DescriptorPath $profileDescriptorPath -Key 'path'
    $profileModPath = Get-NormalizedPath -Path ($profileModPath -replace '/', '\')
    if (-not $profileModPath.Equals($RepositoryRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "RIP.mod in isolated profile points at '$profileModPath', expected '$RepositoryRoot'."
    }

    return $ProfileRoot
}

$RepoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$RepoRoot = Get-NormalizedPath -Path $RepoRoot
if ([string]::IsNullOrWhiteSpace($UserDataRoot)) {
    $repoParent = Split-Path -Parent $RepoRoot
    if ((Split-Path -Leaf $repoParent) -eq 'mod') {
        $UserDataRoot = Split-Path -Parent $repoParent
    }
    else {
        $UserDataRoot = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Europa Universalis IV'
    }
}
if ([string]::IsNullOrWhiteSpace($OutputRoot)) {
    $OutputRoot = Join-Path $RepoRoot 'diagnostics\observer_runs'
}
$OutputRoot = Assert-OutputRootIsSafe -RepositoryRoot $RepoRoot -CandidateRoot $OutputRoot
$GameExe = Get-NormalizedPath -Path $GameExe
$UserDataRoot = Get-NormalizedPath -Path $UserDataRoot

if ($Seeds.Count -eq 0) {
    throw 'At least one seed is required.'
}
$distinctSeeds = @($Seeds | Sort-Object -Unique)
if ($distinctSeeds.Count -ne $Seeds.Count) {
    throw 'Seeds must be unique within one batch.'
}
if (-not $Smoke -and -not $ProvisionalPair -and $Seeds.Count -ne 10) {
    Write-Warning "This invocation contains $($Seeds.Count) seed(s), not the required full batch of 10."
}
if ($Smoke -and $Seeds.Count -ne 1) {
    throw 'Smoke mode accepts exactly one seed.'
}
if ($ProvisionalPair -and $Smoke) {
    throw 'Provisional paired runs use the full observer horizon; Smoke cannot be combined with ProvisionalPair.'
}
if ($ProvisionalPair -and $Seeds.Count -ne 1) {
    throw 'ProvisionalPair accepts exactly one seed so each invocation produces one reviewable pair.'
}
if ($NoGui -and -not $ForceStopAfterCompletion) {
    throw 'NoGui requires ForceStopAfterCompletion because the game window cannot be closed interactively.'
}

$GameDirectory = Split-Path -Parent $GameExe
$LauncherSettingsPath = Join-Path $GameDirectory 'launcher-settings.json'
$RepoDescriptorPath = Join-Path $RepoRoot 'descriptor.mod'
$DlcLoadPath = Join-Path $UserDataRoot 'dlc_load.json'
$SettingsPath = Join-Path $UserDataRoot 'settings.txt'
$ExternalDescriptorPath = Join-Path $UserDataRoot 'mod\RIP.mod'
$SaveDirectory = Join-Path $UserDataRoot 'save games'
$LogDirectory = Join-Path $UserDataRoot 'logs'
$RipUserDataRoot = $UserDataRoot
$VanillaUserDataRoot = $null
if ($ProvisionalPair) {
    $RipUserDataRoot = Join-Path ([System.IO.Path]::GetTempPath()) (
        'RIP_observer_rip_' + [guid]::NewGuid().ToString('N')
    )
    $VanillaUserDataRoot = Join-Path ([System.IO.Path]::GetTempPath()) (
        'RIP_observer_vanilla_' + [guid]::NewGuid().ToString('N')
    )
}
$CommandFileDiskPath = Join-Path $RepoRoot ($CommandFileVirtualPath -replace '/', '\')
$SchemaPath = Join-Path $PSScriptRoot 'run-manifest.schema.json'

$requiredFiles = @(
    $GameExe,
    $LauncherSettingsPath,
    $RepoDescriptorPath,
    $DlcLoadPath,
    $SettingsPath,
    $ExternalDescriptorPath,
    $CommandFileDiskPath,
    $SchemaPath,
    (Join-Path $PSScriptRoot 'commands\checkpoint_1500.txt'),
    (Join-Path $PSScriptRoot 'commands\checkpoint_1464.txt'),
    (Join-Path $PSScriptRoot 'commands\checkpoint_1550.txt'),
    (Join-Path $PSScriptRoot 'commands\checkpoint_1600.txt'),
    (Join-Path $PSScriptRoot 'commands\checkpoint_1650.txt'),
    (Join-Path $PSScriptRoot 'commands\smoke_setup.txt'),
    (Join-Path $PSScriptRoot 'commands\smoke_checkpoint_1446.txt')
)
foreach ($requiredFile in $requiredFiles) {
    if (-not (Test-Path -LiteralPath $requiredFile -PathType Leaf)) {
        throw "Required file is missing: $requiredFile"
    }
}
foreach ($requiredDirectory in @($SaveDirectory, $LogDirectory)) {
    if (-not (Test-Path -LiteralPath $requiredDirectory -PathType Container)) {
        throw "Required directory is missing: $requiredDirectory"
    }
}

$launcherSettings = Get-Content -LiteralPath $LauncherSettingsPath -Raw | ConvertFrom-Json
$gameVersion = [string]$launcherSettings.rawVersion
$supportedVersion = Get-DescriptorValue -DescriptorPath $RepoDescriptorPath -Key 'supported_version'
if ($gameVersion -ne $supportedVersion) {
    throw "Game/mod version mismatch: game=$gameVersion mod=$supportedVersion"
}

$externalModPath = Get-DescriptorValue -DescriptorPath $ExternalDescriptorPath -Key 'path'
$externalModPath = Get-NormalizedPath -Path ($externalModPath -replace '/', '\')
if (-not $externalModPath.Equals($RepoRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "RIP.mod points at '$externalModPath', expected '$RepoRoot'."
}

$dlcLoad = Get-Content -LiteralPath $DlcLoadPath -Raw | ConvertFrom-Json
$enabledMods = @($dlcLoad.enabled_mods)
if ($enabledMods.Count -ne 1 -or [string]$enabledMods[0] -ne 'mod/RIP.mod') {
    throw "Expected exactly mod/RIP.mod in dlc_load.json; found: $($enabledMods -join ', ')"
}

$settings = Get-Content -LiteralPath $SettingsPath -Raw
if ($settings -notmatch '(?m)^compress_saves=no\s*$') {
    throw 'Observer completion detection requires compress_saves=no in settings.txt.'
}
if ($settings -notmatch '(?m)^compress_autosave=no\s*$') {
    throw 'Observer checkpoint capture requires compress_autosave=no in settings.txt.'
}
if ($settings -notmatch '(?m)^autosave="YEARLY"\s*$') {
    throw 'Observer checkpoint capture requires autosave="YEARLY" in settings.txt.'
}

$gitState = Get-GitState -RepositoryRoot $RepoRoot
if ($Launch -and $gitState.Dirty -and -not $AllowDirty) {
    throw 'The worktree is dirty. Commit the exact test state or explicitly pass -AllowDirty for a non-release smoke run.'
}

$RuntimeCommandFilesByVariant = @{
    RIP = @()
}
$RuntimeCommandFileArgumentByVariant = @{
    RIP = $CommandFileVirtualPath
}
if ($ProvisionalPair) {
    $RuntimeCommandFilesByVariant['vanilla'] = @()
    $RuntimeCommandFileArgumentByVariant['vanilla'] = $CommandFileVirtualPath
}
if ($Launch) {
    if ($ProvisionalPair) {
        $RipUserDataRoot = New-IsolatedRipUserDataProfile `
            -ProfileRoot $RipUserDataRoot `
            -TemplateSettingsPath $SettingsPath `
            -TemplateDlcLoadPath $DlcLoadPath `
            -TemplateExternalDescriptorPath $ExternalDescriptorPath `
            -RepositoryRoot $RepoRoot
        $VanillaUserDataRoot = New-IsolatedVanillaUserDataProfile `
            -ProfileRoot $VanillaUserDataRoot `
            -TemplateSettingsPath $SettingsPath
    }

    $commandBundleName = 'rip_observer_commands_' + [DateTime]::UtcNow.ToString('yyyyMMdd_HHmmssfffZ')
    $commandDestinations = @{ RIP = $RipUserDataRoot }
    if ($ProvisionalPair) {
        $commandDestinations['vanilla'] = $VanillaUserDataRoot
    }
    foreach ($variant in $commandDestinations.Keys) {
        $variantPrefix = $commandBundleName + '_' + $variant
        $commandBundle = New-ObserverCommandBundle `
            -SourceDirectory (Join-Path $PSScriptRoot 'commands') `
            -DestinationDirectory $commandDestinations[$variant] `
            -BundlePrefix $variantPrefix `
            -DisableGui:$NoGui
        $RuntimeCommandFilesByVariant[$variant] = @($commandBundle.Files)
        $expectedRuntimeName = $variantPrefix + '_' + [System.IO.Path]::GetFileName($CommandFileDiskPath)
        $runtimeCommandFilePath = $commandBundle.Files |
            Where-Object { [System.IO.Path]::GetFileName($_) -eq $expectedRuntimeName } |
            Select-Object -First 1
        if ([string]::IsNullOrWhiteSpace([string]$runtimeCommandFilePath)) {
            throw "Staged setup command was not found: $expectedRuntimeName"
        }
        $RuntimeCommandFileArgumentByVariant[$variant] = [System.IO.Path]::GetFileName($runtimeCommandFilePath)
    }
}

$plannedRuns = @()
$plannedStartTag = $(if ($ProvisionalPair) { 'POL' } else { 'KIE' })
for ($seedIndex = 0; $seedIndex -lt $Seeds.Count; $seedIndex++) {
    $seed = $Seeds[$seedIndex]
    $variants = $(if ($ProvisionalPair) { @('RIP', 'vanilla') } else { @('RIP') })
    foreach ($variant in $variants) {
        $runUserDataRoot = $RipUserDataRoot
        $runEnabledMods = @('mod/RIP.mod')
        if ($variant -eq 'vanilla') {
            $runUserDataRoot = $VanillaUserDataRoot
            $runEnabledMods = @()
        }
        $quotedUserDataRoot = $runUserDataRoot.Replace('"', '\"')
        $arguments = @(
            '-debug_mode',
            "-start_tag=$plannedStartTag",
            "-seed=$seed",
            "-userdir=`"$quotedUserDataRoot`""
        )
        $runtimeCommandArgument = $RuntimeCommandFileArgumentByVariant[$variant]
        if ($BootstrapMode -eq 'AutoRun') {
            # EU4 itself prefixes this startup value with `run_commands `.
            $arguments += ("-auto_run=$runtimeCommandArgument")
        }
        $runNumber = $plannedRuns.Count + 1
        $runId = if ($ProvisionalPair) {
            'seed_{0}_{1}' -f $seed, $variant.ToLowerInvariant()
        }
        else {
            'run_{0:D2}' -f $runNumber
        }
        $plannedRuns += [pscustomobject]@{
            RunId             = $runId
            Seed              = $seed
            StartTag          = $plannedStartTag
            Variant           = $variant
            PairId            = $(if ($ProvisionalPair) { "seed_$seed" } else { $null })
            EnabledMods       = $runEnabledMods
            UserDataRoot      = $runUserDataRoot
            CommandFileArgument = $runtimeCommandArgument
            RuntimeCommandFiles = @($RuntimeCommandFilesByVariant[$variant])
            ManualConsoleLine = "run_commands `"$runtimeCommandArgument`""
            Arguments         = $arguments
        }
    }
}

$plan = [pscustomobject]@{
    Mode              = $(if ($Launch) { 'launch' } else { 'dry-run' })
    RepositoryRoot    = $RepoRoot
    RunMode           = $(if ($ProvisionalPair) { 'provisional-pair' } else { 'single' })
    GitHead           = $gitState.Head
    GitDirty          = $gitState.Dirty
    GameExe           = $GameExe
    GameVersion       = $gameVersion
    EnabledMods       = $enabledMods
    UserDataRoot      = $UserDataRoot
    OutputRoot        = $OutputRoot
    BootstrapMode     = $BootstrapMode
    NoGui              = [bool]$NoGui
    Smoke             = [bool]$Smoke
    TargetYear        = $TargetYear
    StartTag          = $plannedStartTag
    RipUserDataRoot   = $RipUserDataRoot
    VanillaUserDataRoot = $VanillaUserDataRoot
    ManualConsoleLine = "run_commands `"$($RuntimeCommandFileArgumentByVariant['RIP'])`""
    Runs              = $plannedRuns
}

if (-not $Launch) {
    $plan | ConvertTo-Json -Depth 8
    return
}

if (-not (Test-Path -LiteralPath $OutputRoot)) {
    New-Item -ItemType Directory -Path $OutputRoot | Out-Null
}
$batchPrefix = $(if ($ProvisionalPair) { 'pair' } elseif ($Smoke) { 'smoke' } else { 'observer' })
$batchName = '{0}_{1}' -f $batchPrefix, ([DateTime]::UtcNow.ToString('yyyyMMdd_HHmmssfffZ'))
$batchDirectory = Join-Path $OutputRoot $batchName
if (Test-Path -LiteralPath $batchDirectory) {
    throw "Refusing to reuse existing batch directory: $batchDirectory"
}
New-Item -ItemType Directory -Path $batchDirectory | Out-Null

$sourceEvidence = New-SourceSnapshot `
    -RepositoryRoot $RepoRoot `
    -SnapshotRoot (Join-Path $batchDirectory 'source_snapshot') `
    -InventoryPath (Join-Path $batchDirectory 'source-inventory.json')

if ($ProvisionalPair) {
    $ripDescriptorPath = Join-Path $RipUserDataRoot 'mod\RIP.mod'
    $snapshotModPath = $sourceEvidence.Root.Replace('\', '/')
    Set-DescriptorValue -DescriptorPath $ripDescriptorPath -Key 'path' -Value $snapshotModPath

    $configuredModPath = Get-DescriptorValue -DescriptorPath $ripDescriptorPath -Key 'path'
    $configuredModPath = Get-NormalizedPath -Path ($configuredModPath -replace '/', '\')
    $snapshotRoot = Get-NormalizedPath -Path $sourceEvidence.Root
    if (-not $configuredModPath.Equals($snapshotRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Isolated RIP profile points at '$configuredModPath', expected immutable snapshot '$snapshotRoot'."
    }
}

$batchResults = @()
foreach ($plannedRun in $plannedRuns) {
    $integrityRoot = $(if ($ProvisionalPair) { $sourceEvidence.Root } else { $RepoRoot })
    $preRunFingerprint = Get-InventoryFingerprint -Inventory @(
        Get-SourceInventory -RepositoryRoot $integrityRoot
    )
    if ($preRunFingerprint -ne $sourceEvidence.Fingerprint) {
        throw 'Engine-loaded source changed after the batch snapshot was created.'
    }

    $runDirectory = Join-Path $batchDirectory $plannedRun.RunId
    New-Item -ItemType Directory -Path $runDirectory | Out-Null

    $runUserDataRoot = $plannedRun.UserDataRoot
    $runSaveDirectory = Join-Path $runUserDataRoot 'save games'
    $runLogDirectory = Join-Path $runUserDataRoot 'logs'
    $runDlcLoadPath = Join-Path $runUserDataRoot 'dlc_load.json'
    $runSettingsPath = Join-Path $runUserDataRoot 'settings.txt'
    $runExternalDescriptorPath = Join-Path $runUserDataRoot 'mod\RIP.mod'
    $startedUtc = [DateTime]::UtcNow
    $manifestPath = Join-Path $runDirectory 'manifest.json'
    $manifest = [pscustomobject]@{
        schema_version  = '1.0'
        run_id          = $plannedRun.RunId
        status          = 'running'
        provisional     = [bool]$ProvisionalPair
        seed            = $plannedRun.Seed
        started_at_utc  = $startedUtc.ToString('o')
        completed_at_utc = $null
        repository      = [pscustomobject]@{
            root         = $RepoRoot
            head         = $gitState.Head
            dirty        = $gitState.Dirty
            status_lines = @($gitState.StatusLines)
            source_snapshot = $sourceEvidence.Root
            source_inventory = $sourceEvidence.Inventory
            source_inventory_sha256 = $sourceEvidence.Fingerprint
            source_file_count = $sourceEvidence.FileCount
        }
        game            = [pscustomobject]@{
            executable        = $GameExe
            version           = $gameVersion
            supported_version = $supportedVersion
            bootstrap_mode    = $BootstrapMode
            no_gui            = [bool]$NoGui
            smoke             = [bool]$Smoke
            start_tag         = $plannedRun.StartTag
            variant           = $plannedRun.Variant
            pair_id           = $plannedRun.PairId
            enabled_mods      = @($plannedRun.EnabledMods)
            command_file      = $plannedRun.CommandFileArgument
            arguments         = @($plannedRun.Arguments)
        }
        user_data_root   = $runUserDataRoot
        completion       = [pscustomobject]@{
            target_year      = $TargetYear
            requested_checkpoint_years = @($RequiredCheckpointYears)
            detected_save    = $null
            detected_date    = $null
            process_exit_code = $null
            forced_stop      = $false
        }
        artifacts        = [pscustomobject]@{
            saves        = @()
            logs         = @()
            configuration = @()
        }
        errors           = @()
    }
    Write-JsonFile -Path $manifestPath -Value $manifest

    if ($plannedRun.Variant -eq 'vanilla') {
        $vanillaDlcLoad = Get-Content -LiteralPath $runDlcLoadPath -Raw | ConvertFrom-Json
        if (@($vanillaDlcLoad.enabled_mods).Count -ne 0) {
            throw "Refusing vanilla launch because its isolated profile enables mods: $runUserDataRoot"
        }
        if (Test-Path -LiteralPath $runExternalDescriptorPath) {
            throw "Refusing vanilla launch because a RIP descriptor exists in its isolated profile: $runExternalDescriptorPath"
        }
    }

    Write-Host "Starting $($plannedRun.RunId), seed $($plannedRun.Seed)."
    $launchParameters = @{
        FilePath         = $GameExe
        WorkingDirectory = $GameDirectory
        ArgumentList     = $plannedRun.Arguments
        PassThru         = $true
    }
    if ($BootstrapMode -eq 'AutoRun') {
        $launchParameters.WindowStyle = 'Hidden'
    }
    $process = Start-Process @launchParameters
    if ($BootstrapMode -eq 'ManualConsole') {
        Write-Host "When the map loads, enter in the EU4 console: $($plannedRun.ManualConsoleLine)"
    }

    $deadlineUtc = $startedUtc.AddMinutes($TimeoutMinutes)
    $endpoint = $null
    $checkpointSaves = @()
    $capturedCheckpointByYear = @{}
    $saveArchive = Join-Path $runDirectory 'saves'
    New-Item -ItemType Directory -Path $saveArchive | Out-Null
    while ([DateTime]::UtcNow -lt $deadlineUtc) {
        $freshSaves = @(Get-FreshRunSaves -SaveDirectory $runSaveDirectory -RunStartedUtc $startedUtc)
        foreach ($requiredYear in $RequiredCheckpointYears) {
            if ($capturedCheckpointByYear.ContainsKey($requiredYear)) {
                continue
            }

            $candidate = $freshSaves |
                Where-Object { $_.Year -eq $requiredYear } |
                Sort-Object SortKey, Name |
                Select-Object -Last 1
            if ($null -eq $candidate) {
                continue
            }

            Wait-FileStable -Path $candidate.Path
            $destinationName = 'checkpoint_{0}.eu4' -f $requiredYear
            $destination = Join-Path $saveArchive $destinationName
            Copy-Item -LiteralPath $candidate.Path -Destination $destination
            $captured = Get-Eu4SaveMetadata -Path $destination
            if ($null -eq $captured -or $captured.Year -ne $requiredYear) {
                throw "Archived checkpoint validation failed for year $requiredYear."
            }
            $capturedCheckpointByYear[$requiredYear] = $captured
            Write-Host "Captured checkpoint $requiredYear from $($candidate.Name)."
        }

        $checkpointSaves = @($capturedCheckpointByYear.Values | Sort-Object Year)
        if ($capturedCheckpointByYear.ContainsKey($TargetYear)) {
            $endpoint = $capturedCheckpointByYear[$TargetYear]
        }
        if ($null -ne $endpoint) {
            break
        }

        if ($process.HasExited) {
            break
        }

        Start-Sleep -Seconds $PollSeconds
    }

    if ($null -eq $endpoint) {
        if ($process.HasExited) {
            $manifest.status = 'failed'
            $manifest.errors = @("EU4 exited before the $TargetYear checkpoint was archived.")
        }
        else {
            $manifest.status = 'timed_out'
            $manifest.errors = @("The $TargetYear checkpoint was not archived within $TimeoutMinutes minutes. EU4 was left running.")
        }
    }
    else {
        $manifest.completion.detected_save = $endpoint.Name
        $manifest.completion.detected_date = $endpoint.DateText
        Write-Host "Detected endpoint $($endpoint.Name), date $($endpoint.DateText)."

        $missingCheckpointYears = @(
            $RequiredCheckpointYears | Where-Object {
                $requiredYear = $_
                -not $capturedCheckpointByYear.ContainsKey($requiredYear)
            }
        )

        if (-not $process.HasExited -and $ForceStopAfterCompletion) {
            Start-Sleep -Seconds 3
            Stop-Process -Id $process.Id -Force
            $process.WaitForExit()
            $manifest.completion.forced_stop = $true
        }
        elseif (-not $process.HasExited) {
            Write-Host 'Endpoint is archived. Close EU4 normally to flush logs and continue.'
            $process.WaitForExit()
        }

        if ($missingCheckpointYears.Count -gt 0) {
            $manifest.status = 'failed'
            $manifest.errors = @(
                'Endpoint was reached, but required checkpoint years are missing: ' +
                ($missingCheckpointYears -join ', ')
            )
        }
        else {
            $manifest.status = 'completed'
        }
    }

    $manifest.artifacts.saves = @($checkpointSaves | ForEach-Object { $_.Path })

    if ($process.HasExited) {
        $manifest.completion.process_exit_code = $process.ExitCode
    }

    $configurationFiles = @($runDlcLoadPath, $runSettingsPath) + @($plannedRun.RuntimeCommandFiles)
    if ($plannedRun.Variant -eq 'RIP') {
        $configurationFiles += $runExternalDescriptorPath
        $configurationFiles += $(if ($ProvisionalPair) {
                Join-Path $sourceEvidence.Root 'descriptor.mod'
            }
            else {
                $RepoDescriptorPath
            })
    }
    $finalArtifacts = Copy-FreshArtifacts `
        -RunDirectory $runDirectory `
        -SaveDirectory $runSaveDirectory `
        -LogDirectory $runLogDirectory `
        -RunStartedUtc $startedUtc `
        -CheckpointSaves @() `
        -ConfigurationFiles $configurationFiles
    $manifest.artifacts.logs = @($finalArtifacts.Logs)
    $manifest.artifacts.configuration = @($finalArtifacts.Configuration)

    $integrityRoot = $(if ($ProvisionalPair) { $sourceEvidence.Root } else { $RepoRoot })
    $postRunFingerprint = Get-InventoryFingerprint -Inventory @(
        Get-SourceInventory -RepositoryRoot $integrityRoot
    )
    if ($postRunFingerprint -ne $sourceEvidence.Fingerprint) {
        $manifest.status = 'failed'
        $manifest.errors = @($manifest.errors) + 'Engine-loaded source changed during the run.'
    }

    if ($manifest.status -eq 'completed') {
        $archivedGameLog = $manifest.artifacts.logs |
            Where-Object { [System.IO.Path]::GetFileName($_) -eq 'game.log' } |
            Select-Object -First 1
        if ([string]::IsNullOrWhiteSpace([string]$archivedGameLog)) {
            $manifest.status = 'failed'
            $manifest.errors = @($manifest.errors) + 'Fresh game.log was not archived.'
        }
        else {
            $gameLogText = Get-Content -LiteralPath $archivedGameLog -Raw
            if ($gameLogText -notmatch 'Start-date:\s*1444\.11\.11') {
                $manifest.status = 'failed'
                $manifest.errors = @($manifest.errors) + 'Archived game.log does not prove a 1444.11.11 start.'
            }
        }
    }

    $manifest.completed_at_utc = [DateTime]::UtcNow.ToString('o')
    Write-JsonFile -Path $manifestPath -Value $manifest

    $batchResults += [pscustomobject]@{
        run_id        = $manifest.run_id
        seed          = $manifest.seed
        status        = $manifest.status
        detected_date = $manifest.completion.detected_date
        manifest      = $manifestPath
    }
    Write-JsonFile -Path (Join-Path $batchDirectory 'batch-summary.json') -Value ([pscustomobject]@{
        schema_version = '1.0'
        generated_at_utc = [DateTime]::UtcNow.ToString('o')
        repository_head = $gitState.Head
        source_inventory_sha256 = $sourceEvidence.Fingerprint
        results = @($batchResults)
    })

    if ($manifest.status -ne 'completed') {
        throw "$($plannedRun.RunId) ended with status '$($manifest.status)'; remaining seeds were not started."
    }
}

Write-Host "Observer batch complete. Evidence: $batchDirectory"
