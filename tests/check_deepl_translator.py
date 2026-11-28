"""Offline regression checks for tools/translate_deepl.py and credential safety."""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import translate_deepl as td

SECRET_RE = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}:fx\b",
    re.I,
)


class FakeTransport:
    def get_usage(self) -> dict:
        return {"character_count": 100, "character_limit": 500000}

    def translate_batch(self, texts, target_lang, source_lang="EN"):
        prefix = {
            "DE": "DE_TXT",
            "ES": "ES_TXT",
            "FR": "FR_TXT\u202f:",
            "UK": "УКР_ТЕКСТ",
        }.get(target_lang, target_lang)
        return [f"{prefix} {t}" for t in texts]


def check_no_leaked_secrets() -> None:
    for folder in ("tools", "tests", "events", "decisions", "missions", "localisation", "common"):
        base = ROOT / folder
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in (".py", ".txt", ".yml", ".json", ".md"):
                continue
            text = path.read_text(encoding="utf-8-sig", errors="ignore")
            assert not SECRET_RE.search(text), f"DeepL API key leaked in tracked file {path}"

    res = subprocess.run(
        ["git", "check-ignore", "-q", ".env"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, ".env must be ignored by .gitignore"


def check_token_protection_and_sanitization() -> None:
    sample = (
        "Envoys from [From.GetName] ($PROV281$) demand §Y60%§! in [Root.GetUZHIdentityCultureAdjective] "
        "lands\\n\\nSpend £adm£ and \"keep\" order."
    )
    xml, tokens = td.protect_eu4_tokens(sample)
    assert '<ph id="0">[From.GetName]</ph>' in xml
    assert '<ph id="1">$PROV281$</ph>' in xml
    styled = "The $REFORM|Y$ reform has ended."
    styled_xml, styled_tokens = td.protect_eu4_tokens(styled)
    assert styled_tokens == ["$REFORM|Y$"]
    assert td.restore_eu4_tokens(styled_xml, styled_tokens) == styled
    assert "§Y" in xml and "£adm£" in xml
    restored = td.restore_eu4_tokens(xml, tokens)
    assert restored == sample, (restored, sample)

    # Planted dropped placeholder must fail.
    broken_xml = xml.replace('<ph id="0">[From.GetName]</ph>', "")
    try:
        td.restore_eu4_tokens(broken_xml, tokens)
    except ValueError:
        pass
    else:
        raise AssertionError("Failed to detect dropped <ph> placeholder")

    # French narrow NBSP must sanitize to cp1252-safe ASCII space, while UK keeps Cyrillic.
    fr_clean = td.sanitize_for_paradox_yml("Accord\u202f: «oui» — \"non\"", "FR")
    fr_clean.encode("cp1252")
    assert "\u202f" not in fr_clean and '"' not in fr_clean
    uk_clean = td.sanitize_for_paradox_yml("Привіт, світе!", "UK")
    assert "Привіт" in uk_clean


def check_multi_lang_and_yml_roundtrip() -> None:
    fake = FakeTransport()
    out = td.translate_texts(
        ["Hello [From.GetName]!"],
        ["DE", "ES", "FR", "UK"],
        transport=fake,
        source_lang="EN",
        for_paradox_yml=True,
    )
    assert set(out) == {"DE", "ES", "FR", "UK"}
    for lang, vals in out.items():
        assert "[From.GetName]" in vals[0], (lang, vals)
        assert "\u202f" not in vals[0]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        src = tmp_dir / "RIP_test_l_english.yml"
        src.write_bytes(
            td.BOM
            + (
                'l_english:\r\n'
                ' test.1.t:0 "Title for [Root.GetName]"\r\n'
                ' test.1.a:0 "Keep §Ycustoms§!"\r\n'
            ).encode("utf-8")
        )
        dest_fr = tmp_dir / "RIP_test_l_french.yml"
        dest_fr.write_bytes(
            td.BOM + 'l_french:\r\n test.1.t:0 "Titre pour [Root.GetName]"\r\n'.encode("utf-8")
        )
        counts = td.translate_yml_file(
            src,
            ["FR", "DE", "ES", "UK"],
            transport=fake,
            only_missing=True,
        )
        assert counts[dest_fr] == 1
        raw_fr = dest_fr.read_bytes()
        assert raw_fr.startswith(td.BOM) and not raw_fr.startswith(td.BOM + td.BOM)
        fr_text = raw_fr.decode("utf-8-sig")
        assert fr_text.splitlines()[0] == "l_french:"
        assert 'test.1.t:0 "Titre pour [Root.GetName]"' in fr_text
        assert "FR_TXT : Keep §Ycustoms§!" in fr_text
        uk_text = (tmp_dir / "RIP_test_l_ukrainian.yml").read_text(encoding="utf-8-sig")
        assert uk_text.splitlines()[0] == "l_ukrainian:"
        assert "УКР_ТЕКСТ" in uk_text


def main() -> int:
    check_no_leaked_secrets()
    check_token_protection_and_sanitization()
    check_multi_lang_and_yml_roundtrip()
    print("DEEPL TRANSLATOR CHECK PASS: secret isolation, EU4 token protection, cp1252/BOM hygiene, and 4-language roundtrip verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
