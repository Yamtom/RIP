"""Pre-production harness for local AI-text detection (Binoculars 4-bit / RADAR)
calibrated against Vanilla EU4 1.37.5 prose, plus safe comment-only code audit.

Modes:
  --dry-run             No GPU / torch required: audits hardware, VRAM headroom,
                        Vanilla vs RIP corpus counts (EFIGS + docs/*.uk.md),
                        model presets, and Clausewitz comment-humanization surface.
  --calibrate-vanilla   Scores a Vanilla EU4 prose sample with Binoculars 4-bit
                        to derive the human false-positive threshold (p5/p10).
  --scan-rip            Scores hand-maintained RIP prose (>= min-words) and writes
                        diagnostics/ai_style_audit/binoculars_scores.csv.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import random
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from audit_eu4_loc import VANILLA, catalogue, plain, preferred  # noqa: E402
from train_vanilla_style import LANGUAGES, generator_owned_loc_files  # noqa: E402


PRESETS = {
    "qwen25-3b-4bit": {
        "observer": "Qwen/Qwen2.5-3B",
        "performer": "Qwen/Qwen2.5-3B-Instruct",
        "vram_gb_est": 4.5,
        "languages": "EN/FR/DE/ES/UK (multilingual, no HF login)",
        "recommended_for": "RTX 5060M 8 GB & RTX 3060 12 GB",
    },
    "gemma2-2b-4bit": {
        "observer": "google/gemma-2-2b",
        "performer": "google/gemma-2-2b-it",
        "vram_gb_est": 3.5,
        "languages": "EN/FR/DE/ES/UK (requires HF license acceptance)",
        "recommended_for": "RTX 5060M 8 GB tight VRAM",
    },
    "falcon-7b-4bit": {
        "observer": "tiiuae/falcon-7b",
        "performer": "tiiuae/falcon-7b-instruct",
        "vram_gb_est": 8.5,
        "languages": "EN primarily (weak on UK)",
        "recommended_for": "RTX 3060 12 GB (Ollama unloaded)",
    },
    "radar-roberta": {
        "observer": "TrustSafeAI/RADAR-Vicuna-7B",
        "performer": None,
        "vram_gb_est": 1.5,
        "languages": "EN primarily (fast 512-tok RoBERTa-large classifier)",
        "recommended_for": "Rapid EN triage alongside Ollama",
    },
}


def query_gpu() -> dict:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,memory.free",
             "--format=csv,noheader,nounits"],
            text=True, encoding="utf-8", errors="replace", timeout=5,
        ).strip().splitlines()
        if out:
            name, total, used, free = [p.strip() for p in out[0].split(",")]
            return {
                "name": name,
                "total_mib": int(total),
                "used_mib": int(used),
                "free_mib": int(free),
            }
    except Exception as exc:
        return {"error": str(exc)}
    return {"error": "No GPU returned by nvidia-smi"}


def audit_comment_surface() -> dict:
    """Count Clausewitz script files & comment lines safe for comment-only humanization."""
    dirs = ("common", "decisions", "events", "missions", "history", "interface")
    files = 0
    comment_lines = 0
    protected_header_lines = 0
    code_lines = 0
    for d in dirs:
        dp = ROOT / d
        if not dp.exists():
            continue
        for p in dp.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in (".txt", ".gui", ".gfx"):
                continue
            files += 1
            for line in p.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
                s = line.strip()
                if not s:
                    continue
                if s.startswith("#"):
                    low = s.lower()
                    if any(w in low for w in ("generated", "generator", "source:", "https://", "do not edit", "keep")):
                        protected_header_lines += 1
                    else:
                        comment_lines += 1
                else:
                    code_lines += 1
    return {
        "script_files": files,
        "code_lines": code_lines,
        "editable_comment_lines": comment_lines,
        "protected_generator_or_source_comments": protected_header_lines,
    }


def collect_prose_corpus(min_words: int = 50) -> dict:
    van, _ = catalogue(VANILLA)
    mod, _ = catalogue(ROOT / "localisation")
    gen_owned = generator_owned_loc_files()

    summary: dict[str, dict] = {}
    for lang in LANGUAGES:
        van_count = 0
        rip_hand = 0
        rip_gen = 0
        for (l, k), copies in van.items():
            if l == lang and len(plain(preferred(copies)[0].text).split()) >= min_words:
                van_count += 1
        for (l, k), copies in mod.items():
            if l != lang:
                continue
            e = preferred(copies)[0]
            if (l, k) in van and preferred(van[(l, k)])[0].text == e.text:
                continue
            if len(plain(e.text).split()) >= min_words:
                if e.file in gen_owned:
                    rip_gen += 1
                else:
                    rip_hand += 1
        summary[lang] = {
            "vanilla_ge_min_words": van_count,
            "rip_hand_maintained_ge_min_words": rip_hand,
            "rip_generator_owned_ge_min_words": rip_gen,
        }

    uk_docs = sorted((ROOT / "docs").glob("*.uk.md"))
    uk_paragraphs = 0
    for doc in uk_docs:
        for para in re.split(r"\n\s*\n", doc.read_text(encoding="utf-8", errors="ignore")):
            clean = para.strip()
            if clean and not clean.startswith(("#", "|", "```", "-", "*")) and len(clean.split()) >= min_words:
                uk_paragraphs += 1
    return {"languages": summary, "uk_docs_files": len(uk_docs), "uk_docs_paragraphs_ge_min_words": uk_paragraphs}


def run_dry_run(min_words: int, out_dir: Path) -> int:
    gpu = query_gpu()
    corpus = collect_prose_corpus(min_words=min_words)
    comments = audit_comment_surface()
    report = {
        "gpu": gpu,
        "min_words": min_words,
        "presets": PRESETS,
        "corpus": corpus,
        "clausewitz_comment_surface": comments,
        "safety_policy": {
            "code_humanization": "COMMENTS ONLY (never alter Clausewitz IDs, triggers, effects, scopes, modifiers, or numbers).",
            "localisation_humanization": "Hand-maintained files only; preserve [...], $...$, £...£, § codes, \\n, and numbers via audit_eu4_loc.preservation().",
            "gpu_contention": "Unload Ollama (bonsai-2:27b) before running Binoculars 4-bit on RTX 3060 12 GB.",
        },
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "preprod_report.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("=== AI DETECTOR PRE-PRODUCTION DRY RUN ===")
    if "error" in gpu:
        print(f"GPU: {gpu['error']}")
    else:
        print(f"GPU: {gpu['name']} | total={gpu['total_mib']} MiB, used={gpu['used_mib']} MiB, free={gpu['free_mib']} MiB")
    print(f"Prose corpus (>= {min_words} words):")
    for lang, stats in corpus["languages"].items():
        print(f"  {lang:8s}: vanilla={stats['vanilla_ge_min_words']:5d} | "
              f"RIP hand={stats['rip_hand_maintained_ge_min_words']:4d} | "
              f"RIP gen={stats['rip_generator_owned_ge_min_words']:4d}")
    print(f"  uk docs : {corpus['uk_docs_files']} files, {corpus['uk_docs_paragraphs_ge_min_words']} paragraphs >= {min_words}w")
    print(f"Clausewitz scripts: {comments['script_files']} files, "
          f"{comments['code_lines']} code lines (LOCKED), "
          f"{comments['editable_comment_lines']} editable comment lines, "
          f"{comments['protected_generator_or_source_comments']} protected header/source comments")
    print(f"Report written: {out_path}")
    return 0


def load_detector(preset_name: str, cpu: bool = False):
    """Load either a Binoculars 4-bit pair or RADAR RoBERTa sequence classifier."""
    preset = PRESETS[preset_name]
    if preset["performer"] is None:
        try:
            import torch  # type: ignore
            from transformers import AutoModelForSequenceClassification, AutoTokenizer  # type: ignore
        except ImportError as exc:
            raise SystemExit(
                "transformers/torch are not installed in this Python interpreter. "
                "Run tools/setup_ai_detector_env.ps1 first, then invoke with "
                r"M:\AI_Cache\venvs\rip-ai-detector\Scripts\python.exe"
            ) from exc

        class RadarScorer:
            def __init__(self, model_id: str, force_cpu: bool):
                self.tok = AutoTokenizer.from_pretrained(model_id)
                self.device = "cpu" if (force_cpu or not torch.cuda.is_available()) else "cuda:0"
                self.model = AutoModelForSequenceClassification.from_pretrained(model_id).to(self.device).eval()

            def compute_score(self, text: str) -> float:
                # Return P(human) = 1 - P(AI) so lower score means higher AI likelihood, matching Binoculars.
                inputs = self.tok(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
                with torch.no_grad():
                    probs = torch.softmax(self.model(**inputs).logits, dim=-1)[0]
                ai_idx = 0
                for idx, lbl in getattr(self.model.config, "id2label", {}).items():
                    if "ai" in str(lbl).lower() or "fake" in str(lbl).lower() or "machine" in str(lbl).lower():
                        ai_idx = int(idx)
                return float(1.0 - probs[ai_idx].item())

        return RadarScorer(preset["observer"], cpu)

    try:
        from binoculars import Binoculars  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Binoculars is not installed in this Python interpreter. "
            "Run tools/setup_ai_detector_env.ps1 first, then invoke with "
            r"M:\AI_Cache\venvs\rip-ai-detector\Scripts\python.exe"
        ) from exc
    return Binoculars(
        observer_name_or_path=preset["observer"],
        performer_name_or_path=preset["performer"],
    )


def run_calibrate(preset: str, lang: str, sample_size: int, min_words: int, out_dir: Path, cpu: bool = False) -> int:
    if lang == "uk_docs":
        raise SystemExit("Calibration uses Vanilla EU4 1.37.5 prose (english/french/german/spanish), not uk_docs.")
    bino = load_detector(preset, cpu=cpu)
    van, _ = catalogue(VANILLA)
    pool = [
        (k, plain(preferred(copies)[0].text))
        for (l, k), copies in van.items()
        if l == lang and len(plain(preferred(copies)[0].text).split()) >= min_words
    ]
    random.Random(42).shuffle(pool)
    sample = pool[:sample_size]
    scores = []
    for key, text in sample:
        scores.append({"key": key, "words": len(text.split()), "score": float(bino.compute_score(text))})
    vals = sorted(r["score"] for r in scores)
    p5 = vals[int(0.05 * (len(vals) - 1))] if vals else 0.0
    p10 = vals[int(0.10 * (len(vals) - 1))] if vals else 0.0
    med = vals[len(vals) // 2] if vals else 0.0
    out_dir.mkdir(parents=True, exist_ok=True)
    cal = {"preset": preset, "language": lang, "sample": len(scores), "p5": p5, "p10": p10, "median": med}
    (out_dir / f"vanilla_calibration_{preset}_{lang}.json").write_text(
        json.dumps(cal, indent=2) + "\n", encoding="utf-8"
    )
    print(f"CALIBRATION DONE: {cal}")
    return 0


def run_scan_rip(preset: str, lang: str, min_words: int, limit: int, out_dir: Path, cpu: bool = False) -> int:
    bino = load_detector(preset, cpu=cpu)
    rows = []
    threshold = None

    if lang == "uk_docs":
        for doc in sorted((ROOT / "docs").glob("*.uk.md")):
            lines = doc.read_text(encoding="utf-8", errors="ignore").splitlines()
            para: list[str] = []
            start_line = 1
            for idx, ln in enumerate(lines + [""], 1):
                if ln.strip():
                    if not para:
                        start_line = idx
                    para.append(ln)
                elif para:
                    block = "\n".join(para).strip()
                    para = []
                    if block and not block.startswith(("#", "|", "```", "-", "*")):
                        wc = len(block.split())
                        if wc >= min_words:
                            sc = float(bino.compute_score(block))
                            rows.append({
                                "language": "uk_docs",
                                "key": f"{doc.name}#L{start_line}",
                                "file": doc.relative_to(ROOT).as_posix(),
                                "line": start_line,
                                "words": wc,
                                "binoculars_score": f"{sc:.4f}",
                                "below_vanilla_p5": "n/a",
                                "text": block.replace("\n", "\\n"),
                            })
                            if limit and len(rows) >= limit:
                                break
            if limit and len(rows) >= limit:
                break
    else:
        van, _ = catalogue(VANILLA)
        mod, _ = catalogue(ROOT / "localisation")
        gen_owned = generator_owned_loc_files()

        cal_path = out_dir / f"vanilla_calibration_{preset}_{lang}.json"
        threshold = json.loads(cal_path.read_text(encoding="utf-8"))["p5"] if cal_path.exists() else None

        for (l, k), copies in sorted(mod.items()):
            if l != lang:
                continue
            e = preferred(copies)[0]
            if e.file in gen_owned:
                continue
            if (l, k) in van and preferred(van[(l, k)])[0].text == e.text:
                continue
            clean = plain(e.text)
            wc = len(clean.split())
            if wc < min_words:
                continue
            sc = float(bino.compute_score(clean))
            rows.append({
                "language": lang,
                "key": k,
                "file": e.file,
                "line": e.line,
                "words": wc,
                "binoculars_score": f"{sc:.4f}",
                "below_vanilla_p5": "yes" if (threshold is not None and sc < threshold) else "no",
                "text": e.text,
            })
            if limit and len(rows) >= limit:
                break

    rows.sort(key=lambda r: float(r["binoculars_score"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"binoculars_scores_{preset}_{lang}.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["language", "key", "file", "line", "words", "binoculars_score", "below_vanilla_p5", "text"],
            delimiter=";",
        )
        w.writeheader()
        w.writerows(rows)
    print(f"SCAN DONE: {len(rows)} entries -> {csv_path} (vanilla p5={threshold})")
    return 0


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--calibrate-vanilla", action="store_true")
    mode.add_argument("--scan-rip", action="store_true")
    cli.add_argument("--preset", choices=sorted(PRESETS), default="qwen25-3b-4bit")
    cli.add_argument("--language", choices=(*LANGUAGES, "uk_docs"), default="english")
    cli.add_argument("--min-words", type=int, default=50)
    cli.add_argument("--sample-size", type=int, default=250)
    cli.add_argument("--limit", type=int, default=0)
    cli.add_argument("--cpu", action="store_true", help="Force CPU for radar-roberta classifier")
    cli.add_argument("--out-dir", type=Path, default=ROOT / "diagnostics/ai_style_audit")
    args = cli.parse_args()

    if args.dry_run:
        return run_dry_run(args.min_words, args.out_dir)
    if args.calibrate_vanilla:
        return run_calibrate(args.preset, args.language, args.sample_size, args.min_words, args.out_dir, cpu=args.cpu)
    return run_scan_rip(args.preset, args.language, args.min_words, args.limit, args.out_dir, cpu=args.cpu)


if __name__ == "__main__":
    raise SystemExit(main())
