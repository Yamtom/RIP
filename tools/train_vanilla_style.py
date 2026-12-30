"""Train an empirical EU4 1.37.5 localisation style model on installed vanilla
and score every RIP localisation entry against it (all 4 EFIGS languages).

Pure Python (no GPU required) so it can run safely alongside local Ollama jobs.
Outputs:
  - diagnostics/style_model/vanilla_eu4_style_model.json
  - diagnostics/style_model/summary.json
  - diagnostics/style_model/rip_style_outliers.csv
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import statistics
import sys
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from audit_eu4_loc import VANILLA, Entry, catalogue, plain, preferred  # noqa: E402
from rip_localisation_style_rules import GLOSSARY_PATH, classify_role, review_role  # noqa: E402


WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ']{3,}")
SENT_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")
LANGUAGES = ("english", "french", "german", "spanish")

# English essay / LLM register tells that are rare or absent in Paradox EU4 prose.
# Calibrated dynamically against actual vanilla frequencies before scoring.
ENGLISH_ESSAY_PATTERNS = (
    ("em_dash", re.compile(r"—")),
    ("double_hyphen", re.compile(r"(?<!-)\s--\s(?!-)")),
    ("crossroads_cliche", re.compile(r"\b(?:stand|stands|standing)\s+(?:at|before)\s+a\s+crossroads\b", re.I)),
    ("not_only_but_also", re.compile(r"\bnot\s+only\b.{1,60}\bbut\s+also\b", re.I)),
    ("serves_as_a", re.compile(r"\bserves\s+as\s+a\b", re.I)),
    ("marks_a_shift", re.compile(r"\bmarks\s+a\s+(?:pivotal|decisive|new|turning)\b", re.I)),
    ("delve_tapestry", re.compile(r"\b(?:delve|tapestry|multifaceted|nuanced|catalyst|spearhead|underscore[sd]?|cohesive|framework)\b", re.I)),
    ("furthermore_moreover", re.compile(r"\b(?:furthermore|moreover|consequently|nevertheless)\b", re.I)),
)


def generator_owned_loc_files() -> set[str]:
    reg_path = ROOT / "tools/data/generators_registry.json"
    if not reg_path.exists():
        return set()
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    owned: set[str] = set()
    for entry in data.get("generators", []):
        for out in entry.get("outputs", []):
            if out.startswith("localisation/") and out.endswith(".yml"):
                owned.add(out.removeprefix("localisation/"))
    return owned


def text_metrics(text: str) -> dict[str, float]:
    clean = plain(text)
    words = clean.split()
    wc = len(words)
    sents = [s.strip() for s in SENT_SPLIT_RE.split(clean) if s.strip()]
    sc = max(1, len(sents))
    return {
        "words": wc,
        "chars": len(clean),
        "sentences": sc,
        "wps": wc / sc,
        "semicolons": clean.count(";"),
        "em_dashes": clean.count("—"),
        "colons": clean.count(":"),
        "parens": clean.count("("),
        "exclamations": clean.count("!"),
    }


def quantile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = min(len(sorted_vals) - 1, max(0, int(round(q * (len(sorted_vals) - 1)))))
    return float(sorted_vals[idx])


def train_vanilla_model(vanilla_catalogue: dict) -> tuple[dict, dict, dict]:
    """Learn per-(language, role) distributions, word document frequencies, and exemplar pool."""
    stats_buckets: dict[tuple[str, str], list[dict[str, float]]] = defaultdict(list)
    word_df: dict[str, Counter] = defaultdict(Counter)
    prose_docs: dict[str, int] = Counter()
    pattern_rates: dict[str, Counter] = defaultdict(Counter)
    exemplars: dict[tuple[str, str], list[tuple[str, str, set[str], int]]] = defaultdict(list)

    for (lang, key), copies in vanilla_catalogue.items():
        if lang not in LANGUAGES:
            continue
        entry = preferred(copies)[0]
        m = text_metrics(entry.text)
        wc = int(m["words"])
        if wc == 0:
            continue
        role = classify_role(key)
        stats_buckets[(lang, role)].append(m)
        if wc >= 15:
            prose_docs[lang] += 1
            clean = plain(entry.text)
            tokens = {w.lower() for w in WORD_RE.findall(clean)}
            for tok in tokens:
                word_df[lang][tok] += 1
            if lang == "english":
                for pname, rx in ENGLISH_ESSAY_PATTERNS:
                    if rx.search(clean):
                        pattern_rates[lang][pname] += 1
            if 18 <= wc <= 95:
                exemplars[(lang, role)].append((key, entry.text, tokens, wc))

    role_profiles: dict[str, dict] = {}
    for (lang, role), items in sorted(stats_buckets.items()):
        prose = [x for x in items if x["words"] >= 15]
        target = prose if len(prose) >= 20 else items
        wcs = sorted(x["words"] for x in target)
        wpss = sorted(x["wps"] for x in target)
        n = len(target)
        role_profiles[f"{lang}:{role}"] = {
            "count_all": len(items),
            "count_prose": len(prose),
            "words_p10": round(quantile(wcs, 0.10), 1),
            "words_median": round(statistics.median(wcs), 1),
            "words_mean": round(statistics.mean(wcs), 1),
            "words_p90": round(quantile(wcs, 0.90), 1),
            "wps_median": round(statistics.median(wpss), 1),
            "wps_p90": round(quantile(wpss, 0.90), 1),
            "semicolons_per_1k": round(1000.0 * sum(x["semicolons"] for x in target) / n, 2),
            "em_dashes_per_1k": round(1000.0 * sum(x["em_dashes"] for x in target) / n, 2),
            "colons_per_1k": round(1000.0 * sum(x["colons"] for x in target) / n, 2),
            "parens_per_1k": round(1000.0 * sum(x["parens"] for x in target) / n, 2),
            "exclamations_per_1k": round(1000.0 * sum(x["exclamations"] for x in target) / n, 2),
        }

    idf: dict[str, dict[str, float]] = {}
    for lang in LANGUAGES:
        total = max(1, prose_docs[lang])
        idf[lang] = {
            w: round(math.log((total + 1) / (df + 1)) + 1.0, 4)
            for w, df in word_df[lang].items()
            if df >= 5
        }

    model = {
        "source": str(VANILLA),
        "prose_docs_by_language": dict(prose_docs),
        "english_pattern_per_1k_prose": {
            k: round(1000.0 * v / max(1, prose_docs["english"]), 2)
            for k, v in pattern_rates["english"].items()
        },
        "role_profiles": role_profiles,
        "vocab_size_by_language": {lang: len(idf[lang]) for lang in LANGUAGES},
    }
    return model, idf, exemplars


def retrieve_vanilla_exemplars(
    entry: Entry,
    role: str,
    idf_lang: dict[str, float],
    exemplars: dict[tuple[str, str], list[tuple[str, str, set[str], int]]],
    top_k: int = 1,
) -> list[tuple[str, str, float]]:
    pool = exemplars.get((entry.language, role)) or exemplars.get((entry.language, "desc")) or []
    if not pool:
        return []
    clean = plain(entry.text)
    q_tokens = {w.lower() for w in WORD_RE.findall(clean)}
    q_wc = len(clean.split())
    if not q_tokens:
        return []
    q_weights = {t: idf_lang.get(t, 4.0) for t in q_tokens}
    q_norm = math.sqrt(sum(v * v for v in q_weights.values())) or 1.0

    scored: list[tuple[float, str, str]] = []
    for v_key, v_text, v_tokens, v_wc in pool:
        shared = q_tokens & v_tokens
        if not shared:
            continue
        dot = sum(q_weights[t] * idf_lang.get(t, 4.0) for t in shared)
        v_norm = math.sqrt(sum(idf_lang.get(t, 4.0) ** 2 for t in v_tokens)) or 1.0
        cos = dot / (q_norm * v_norm)
        len_pen = 1.0 / (1.0 + abs(v_wc - q_wc) / 40.0)
        scored.append((cos * (0.85 + 0.15 * len_pen), v_key, v_text))
    scored.sort(reverse=True)
    return [(k, t, round(s, 3)) for s, k, t in scored[:top_k]]


def score_rip(
    mod_catalogue: dict,
    vanilla_catalogue: dict,
    model: dict,
    idf: dict,
    exemplars: dict,
    min_words: int = 15,
) -> tuple[list[dict], dict]:
    gen_owned = generator_owned_loc_files()
    role_profiles = model["role_profiles"]
    rip_stats: dict[tuple[str, str], list[dict[str, float]]] = defaultdict(list)
    rip_word_df: dict[str, Counter] = defaultdict(Counter)
    rip_prose_docs: dict[str, int] = Counter()

    live_entries: list[tuple[Entry, str, dict[str, float], bool]] = []
    for (lang, key), copies in sorted(mod_catalogue.items()):
        if lang not in LANGUAGES:
            continue
        entry = preferred(copies)[0]
        if (lang, key) in vanilla_catalogue and preferred(vanilla_catalogue[(lang, key)])[0].text == entry.text:
            continue
        m = text_metrics(entry.text)
        wc = int(m["words"])
        if wc == 0:
            continue
        role = classify_role(key)
        rip_stats[(lang, role)].append(m)
        is_gen = entry.file in gen_owned
        if wc >= min_words:
            rip_prose_docs[lang] += 1
            for tok in {w.lower() for w in WORD_RE.findall(plain(entry.text))}:
                rip_word_df[lang][tok] += 1
            live_entries.append((entry, role, m, is_gen))

    overrep_english: dict[str, float] = {}
    van_en_docs = max(1, model["prose_docs_by_language"].get("english", 1))
    rip_en_docs = max(1, rip_prose_docs.get("english", 1))
    en_idf = idf.get("english", {})
    for word, rip_cnt in rip_word_df["english"].items():
        if rip_cnt < 10:
            continue
        if word in en_idf:
            van_df = (van_en_docs + 1) / math.exp(en_idf[word] - 1.0) - 1.0
            van_rate = max(van_df, 1.0) / van_en_docs
            rip_rate = rip_cnt / rip_en_docs
            ratio = rip_rate / van_rate
            if ratio >= 6.0 and van_df >= 15:
                overrep_english[word] = round(ratio, 1)

    outliers: list[dict] = []
    for entry, role, m, is_gen in live_entries:
        prof = role_profiles.get(f"{entry.language}:{role}") or role_profiles.get(f"{entry.language}:desc")
        if not prof:
            continue
        reasons: list[str] = []
        score = 0.0
        clean = plain(entry.text)
        kind = review_role(entry.key, int(m["words"]))

        if entry.language == "english" and m["em_dashes"] > 0:
            score += 3.5 * m["em_dashes"]
            reasons.append(f"em_dash({int(m['em_dashes'])})")

        if role == "title" and (m["semicolons"] or r"\n" in entry.text):
            score += 2.0
            reasons.append("title_layout")

        if kind == "description" and m["semicolons"] >= 2:
            score += 2.2 * m["semicolons"]
            reasons.append(f"semicolons({int(m['semicolons'])})")
        elif kind == "description" and m["semicolons"] == 1 and m["words"] < 35:
            score += 1.2
            reasons.append("semicolon_short")

        if role in ("event_desc", "desc") and m["parens"] >= 1:
            score += 1.5 * m["parens"]
            reasons.append(f"parens_in_prose({int(m['parens'])})")

        if entry.language == "english" and kind == "description":
            for pname, rx in ENGLISH_ESSAY_PATTERNS:
                if pname == "em_dash":
                    continue
                if rx.search(clean):
                    score += 2.5
                    reasons.append(pname)

        if prof["wps_p90"] > 0 and m["wps"] > max(32.0, prof["wps_p90"] * 1.25):
            score += 1.8
            reasons.append(f"long_sentence({m['wps']:.1f}w/s>p90:{prof['wps_p90']})")
        if prof["words_p90"] > 0 and role in ("desc", "modifier_desc") and m["words"] > max(70.0, prof["words_p90"] * 1.4):
            score += 1.5
            reasons.append(f"verbose({int(m['words'])}w>p90:{prof['words_p90']})")

        if role in ("event_desc", "desc", "modifier_desc") and m["exclamations"] > 0:
            score += 2.0 * m["exclamations"]
            reasons.append(f"exclamation({int(m['exclamations'])})")

        if score >= 2.0:
            outliers.append({
                "score": round(score, 2),
                "language": entry.language,
                "role": role,
                "key": entry.key,
                "file": entry.file,
                "line": entry.line,
                "generator_owned": "yes" if is_gen else "no",
                "words": int(m["words"]),
                "wps": round(m["wps"], 1),
                "reasons": " | ".join(reasons),
                "text": entry.text,
            })

    outliers.sort(key=lambda r: (-r["score"], r["language"], r["file"], r["line"]))

    for row in outliers[:300]:
        dummy = Entry(row["language"], row["key"], row["file"], row["line"], row["text"])
        ex = retrieve_vanilla_exemplars(dummy, row["role"], idf.get(row["language"], {}), exemplars, top_k=1)
        if ex:
            row["vanilla_exemplar_key"] = ex[0][0]
            row["vanilla_exemplar_sim"] = ex[0][2]
            row["vanilla_exemplar_text"] = ex[0][1]
        else:
            row["vanilla_exemplar_key"] = ""
            row["vanilla_exemplar_sim"] = ""
            row["vanilla_exemplar_text"] = ""
    for row in outliers[300:]:
        row["vanilla_exemplar_key"] = ""
        row["vanilla_exemplar_sim"] = ""
        row["vanilla_exemplar_text"] = ""

    rip_role_summary = {}
    for (lang, role), items in sorted(rip_stats.items()):
        prose = [x for x in items if x["words"] >= min_words]
        if not prose:
            continue
        n = len(prose)
        v_prof = role_profiles.get(f"{lang}:{role}", {})
        rip_role_summary[f"{lang}:{role}"] = {
            "rip_prose_count": n,
            "rip_words_median": round(statistics.median(x["words"] for x in prose), 1),
            "vanilla_words_median": v_prof.get("words_median"),
            "rip_semicolons_per_1k": round(1000.0 * sum(x["semicolons"] for x in prose) / n, 1),
            "vanilla_semicolons_per_1k": v_prof.get("semicolons_per_1k"),
            "rip_em_dashes_per_1k": round(1000.0 * sum(x["em_dashes"] for x in prose) / n, 1),
            "vanilla_em_dashes_per_1k": v_prof.get("em_dashes_per_1k"),
        }

    summary = {
        "rip_prose_scored_by_language": dict(rip_prose_docs),
        "outliers_total": len(outliers),
        "outliers_hand_maintained": sum(1 for r in outliers if r["generator_owned"] == "no"),
        "outliers_generator_owned": sum(1 for r in outliers if r["generator_owned"] == "yes"),
        "outliers_by_language": dict(Counter(r["language"] for r in outliers)),
        "outliers_english_em_dash": sum(1 for r in outliers if r["language"] == "english" and "em_dash(" in r["reasons"]),
        "total_score_sum": round(sum(r["score"] for r in outliers), 2),
        "top_overrepresented_english_words_vs_vanilla": sorted(
            overrep_english.items(), key=lambda kv: -kv[1]
        )[:30],
        "role_comparison": rip_role_summary,
    }
    return outliers, summary


def style_sources_fingerprint() -> str:
    digest = sha256()
    for source in (Path(__file__), ROOT / "tools/audit_eu4_loc.py",
                   ROOT / "tools/localisation_replace_layout.py",
                   ROOT / "tools/rip_localisation_style_rules.py", GLOSSARY_PATH):
        digest.update(sha256(source.read_bytes()).digest())
    return digest.hexdigest()


def catalogue_fingerprint(root: Path) -> str:
    if not root.is_dir():
        raise ValueError(f"Каталог локалізації недоступний: {root}")
    digest = sha256(json.dumps(str(root.resolve())).encode())
    for path in sorted(root.rglob("*.yml")):
        digest.update(json.dumps(path.relative_to(root).as_posix()).encode())
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def vanilla_calibration(path: Path, fingerprint: str, vanilla: dict):
    if path.is_file():
        try:
            with gzip.open(path, "rt", encoding="utf-8") as handle:
                saved = json.load(handle)
            if saved["input"] == fingerprint:
                exemplars = {(lang, role): [(key, text, set(tokens), words)
                                            for key, text, tokens, words in items]
                             for lang, role, items in saved["exemplars"]}
                print("Ванільний профіль і зразки з кешу.", flush=True)
                return saved["model"], saved["idf"], exemplars
        except (OSError, EOFError, ValueError, TypeError, KeyError):
            pass
    print("Training empirical Vanilla EU4 1.37.5 style model...", flush=True)
    model, idf, exemplars = train_vanilla_model(vanilla)
    data = {"input": fingerprint, "model": model, "idf": idf,
            "exemplars": [(lang, role, [(key, text, sorted(tokens), words)
                                       for key, text, tokens, words in items])
                          for (lang, role), items in exemplars.items()]}
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        with gzip.open(temp, "wt", encoding="utf-8", compresslevel=1) as handle:
            json.dump(data, handle, ensure_ascii=False)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    return model, idf, exemplars


def publish_stamp(path: Path, stamp: dict) -> None:
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        json.dump(stamp, handle)
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--vanilla", type=Path, default=VANILLA)
    cli.add_argument("--mod", type=Path, default=ROOT / "localisation")
    cli.add_argument("--out-dir", type=Path, default=ROOT / "diagnostics/style_model")
    cli.add_argument("--min-words", type=int, default=15)
    args = cli.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    model_path = args.out_dir / "vanilla_eu4_style_model.json"
    summary_path = args.out_dir / "summary.json"
    csv_path = args.out_dir / "rip_style_outliers.csv"
    stamp_path = args.out_dir / ".style_inputs.json"
    output_paths = (model_path, summary_path, csv_path)
    vanilla_key = style_sources_fingerprint() + catalogue_fingerprint(args.vanilla)
    registry = ROOT / "tools/data/generators_registry.json"
    fingerprint = sha256(json.dumps([
        vanilla_key, catalogue_fingerprint(args.mod), args.min_words,
        sha256(registry.read_bytes() if registry.is_file() else b"").hexdigest(),
    ]).encode()).hexdigest()
    if stamp_path.is_file() and all(path.is_file() for path in output_paths):
        try:
            saved = json.loads(stamp_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            saved = None
        hashes = [sha256(path.read_bytes()).hexdigest() for path in output_paths]
        if saved == {"input": fingerprint, "outputs": hashes}:
            print(f"Готовий профіль з кешу: {csv_path}", flush=True)
            return 0

    print(f"Loading Vanilla EU4 localisation from {args.vanilla}...", flush=True)
    van, vw = catalogue(args.vanilla)
    print(f"Loading RIP localisation from {args.mod}...", flush=True)
    mod, mw = catalogue(args.mod)

    model, idf, exemplars = vanilla_calibration(args.out_dir / ".vanilla_calibration.json.gz", vanilla_key, van)
    print("Scoring all RIP prose entries against Vanilla EU4 register...", flush=True)
    outliers, summary = score_rip(mod, van, model, idf, exemplars, min_words=args.min_words)

    model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        fields = [
            "score", "language", "role", "key", "file", "line", "generator_owned",
            "words", "wps", "reasons", "text",
            "vanilla_exemplar_key", "vanilla_exemplar_sim", "vanilla_exemplar_text",
        ]
        writer = csv.DictWriter(f, fieldnames=fields, delimiter=";")
        writer.writeheader()
        writer.writerows(outliers)
    publish_stamp(stamp_path, {"input": fingerprint,
                              "outputs": [sha256(path.read_bytes()).hexdigest() for path in output_paths]})

    print(f"Trained model: {model_path}")
    print(f"Summary:       {summary_path}")
    print(f"Outliers CSV:  {csv_path} ({len(outliers)} flagged; "
          f"{summary['outliers_hand_maintained']} hand-maintained, "
          f"{summary['outliers_generator_owned']} generator-owned, "
          f"EN em-dash={summary['outliers_english_em_dash']}, "
          f"score_sum={summary['total_score_sum']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
