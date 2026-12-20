# Local AI-text detector (Binoculars) setup for Windows with an NVIDIA GPU.
# ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less files as ANSI.
# The venv is created OUTSIDE the repository so it never ends up in the mod.
# Downloads: torch (~2.5 GB) and the other packages. Model weights (~6 GB,
# Qwen2.5-3B and Qwen2.5-3B-Instruct) are fetched on the first calibrate/scan.
param(
    [string]$EnvPath = "$env:USERPROFILE\ai_detector_env",
    [string]$CudaIndex = "https://download.pytorch.org/whl/cu124"
)
$ErrorActionPreference = "Stop"
python -m venv $EnvPath
$py = Join-Path $EnvPath "Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install torch --index-url $CudaIndex
& $py -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")
& $py (Join-Path $PSScriptRoot "run.py") check
Write-Host "Done. Next: $py $PSScriptRoot\run.py calibrate"
