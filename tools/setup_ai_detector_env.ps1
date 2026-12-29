<#
.SYNOPSIS
  Prepares an isolated Python 3.11 + CUDA + Binoculars (4-bit NF4) venv on M:\AI_Cache
  for local AI-text auditing on RTX 3060 (12 GB) or RTX 5060 Mobile (8 GB).

.NOTES
  Run this ONLY after Ollama (bonsai-2:27b) releases GPU VRAM.
  Do NOT run inside the RIP repository folder; venv and weights live in M:\AI_Cache.
  PowerShell 5.1 compatible. UTF-8 without BOM.
#>
param(
    [string]$VenvPath = "M:\AI_Cache\venvs\rip-ai-detector",
    [string]$BinocularsDir = "M:\AI_Cache\Binoculars",
    [string]$HfHome = "M:\AI_Cache\huggingface",
    [string]$PipCache = "M:\AI_Cache\pip-cache"
)

$ErrorActionPreference = "Stop"

Write-Host "=== 1. GPU VRAM Pre-flight Check ==="
nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free --format=csv,noheader
$freeLine = (nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | Select-Object -First 1).Trim()
if ([int]$freeLine -lt 6000) {
    Write-Warning "Only $freeLine MiB VRAM free! Close/unload Ollama before running Binoculars 4-bit (requires ~4.5-8.5 GiB free)."
}

Write-Host "=== 2. Prepare Cache Directories ==="
New-Item -ItemType Directory -Force -Path $HfHome, $PipCache, (Split-Path $VenvPath -Parent) | Out-Null
$env:HF_HOME = $HfHome
$env:PIP_CACHE_DIR = $PipCache

if (-not (Test-Path "$VenvPath\Scripts\python.exe")) {
    Write-Host "=== 3. Create Python venv at $VenvPath ==="
    python -m venv $VenvPath
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$venvPy = "$VenvPath\Scripts\python.exe"
& $venvPy -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== 4. Install PyTorch CUDA (cu124) & HF Quantization Stack ==="
& $venvPy -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $venvPy -m pip install transformers accelerate bitsandbytes scipy sentencepiece protobuf
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== 5. Clone & Patch Binoculars for 4-bit NF4 ==="
if (-not (Test-Path $BinocularsDir)) {
    git clone https://github.com/ahans30/Binoculars.git $BinocularsDir
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Push-Location $BinocularsDir
try {
    & $venvPy -m pip install -e . --no-deps
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

$patchScript = @'
import os
from pathlib import Path
import re

det = Path(os.environ["RIP_BINOCULARS_DIR"]) / "binoculars" / "detector.py"
src = det.read_text(encoding="utf-8")
if "BitsAndBytesConfig" in src:
    print("detector.py already patched for 4-bit.")
else:
    src = src.replace(
        "from transformers import AutoModelForCausalLM, AutoTokenizer",
        "from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig",
    )
    bnb_snippet = (
        "        if DEVICE_1 != 'cpu':\n"
        "            bnb_cfg = BitsAndBytesConfig(\n"
        "                load_in_4bit=True,\n"
        "                bnb_4bit_quant_type='nf4',\n"
        "                bnb_4bit_compute_dtype=torch.bfloat16 if use_bfloat16 else torch.float16,\n"
        "            )\n"
        "            load_kwargs_1 = {'quantization_config': bnb_cfg}\n"
        "            load_kwargs_2 = {'quantization_config': bnb_cfg}\n"
        "        else:\n"
        "            load_kwargs_1 = {'dtype': torch.float32}\n"
        "            load_kwargs_2 = {'dtype': torch.float32}\n"
    )
    src = re.sub(
        r"(?m)^(\s*)self\.observer_model\s*=\s*AutoModelForCausalLM\.from_pretrained\(",
        lambda m: bnb_snippet + m.group(0),
        src,
        count=1,
    )
    src = re.sub(
        r"(?s)(?:torch_dtype|dtype)\s*=\s*torch\.bfloat16\s+if\s+use_bfloat16\s+else\s+torch\.float32,",
        "**load_kwargs_1,",
        src,
        count=1,
    )
    src = re.sub(
        r"(?s)(?:torch_dtype|dtype)\s*=\s*torch\.bfloat16\s+if\s+use_bfloat16\s+else\s+torch\.float32,",
        "**load_kwargs_2,",
        src,
        count=1,
    )
    if "quantization_config" not in src or "**load_kwargs_2" not in src:
        raise RuntimeError(f"Unexpected detector.py structure in {det}; patch manually for BitsAndBytesConfig.")
    det.write_text(src, encoding="utf-8")
    print("Patched", det)
'@

$env:RIP_BINOCULARS_DIR = $BinocularsDir
$patchScript | & $venvPy -
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== DONE ==="
Write-Host "Next steps once GPU VRAM is free:"
Write-Host "  $venvPy -B tools\ai_detector_preprod.py --calibrate-vanilla --preset qwen25-3b-4bit --sample-size 250"
Write-Host "  $venvPy -B tools\ai_detector_preprod.py --scan-rip --preset qwen25-3b-4bit"
Write-Host "  $venvPy -B tools\ai_detector_preprod.py --scan-rip --preset qwen25-3b-4bit --language uk_docs"
