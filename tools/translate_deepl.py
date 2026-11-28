"""DeepL translation CLI and EU4 Paradox localisation helper.

Loads DEEPL_AUTH_KEY / DEEPL_API_KEY from the environment, repo-root .env, or
~/.env (never hardcoded in source). Uses the official `deepl` Python SDK when
installed and falls back cleanly to DeepL REST API v2 via urllib.request.

Supports multi-target translation (e.g. DE, ES, FR, UK) while protecting EU4
control tokens ([From.GetName], $KEY$, §Y...§!, \\n, £icon£) with XML <ph>
tags and enforcing UTF-8 BOM + cp1252 safety for Latin EU4 targets.
"""
from __future__ import annotations

import argparse
from collections.abc import Sequence
from html import escape, unescape
import json
import os
from pathlib import Path
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BOM = b"\xef\xbb\xbf"

LANG_ALIASES = {
    "EN": ("EN-US", "english"),
    "EN-US": ("EN-US", "english"),
    "EN-GB": ("EN-GB", "english"),
    "ENGLISH": ("EN-US", "english"),
    "DE": ("DE", "german"),
    "GERMAN": ("DE", "german"),
    "FR": ("FR", "french"),
    "FRENCH": ("FR", "french"),
    "ES": ("ES", "spanish"),
    "SPANISH": ("ES", "spanish"),
    "UK": ("UK", "ukrainian"),
    "UKRAINIAN": ("UK", "ukrainian"),
}

LATIN_EU4_TARGETS = {"DE", "ES", "FR"}

EU4_TOKEN_RE = re.compile(
    r"(\[[^\]]+\]|\$[^$\s]+\$|§.|\\n|\\\"|£[A-Za-z0-9_]+£)"
)
PH_TAG_RE = re.compile(r'<ph id="(\d+)">.*?</ph>', re.DOTALL)
YML_ENTRY_RE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):(\d*)\s*"(.*)"\s*(?:#.*)?$')


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, raw_val = stripped.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[7:].strip()
        val = raw_val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def resolve_auth_key(explicit_key: str | None = None) -> str:
    if explicit_key and explicit_key.strip():
        return explicit_key.strip()
    for env_name in ("DEEPL_AUTH_KEY", "DEEPL_API_KEY"):
        val = os.environ.get(env_name, "").strip()
        if val:
            return val
    for env_path in (ROOT / ".env", Path.home() / ".env"):
        parsed = parse_env_file(env_path)
        for env_name in ("DEEPL_AUTH_KEY", "DEEPL_API_KEY"):
            val = parsed.get(env_name, "").strip()
            if val:
                return val
    raise RuntimeError(
        "Не знайдено DEEPL_AUTH_KEY або DEEPL_API_KEY у змінних середовища, .env або ~/.env."
    )


def normalize_target_lang(lang: str) -> tuple[str, str]:
    key = lang.strip().upper()
    if key in LANG_ALIASES:
        return LANG_ALIASES[key]
    return key, key.lower()


def protect_eu4_tokens(text: str) -> tuple[str, list[str]]:
    tokens: list[str] = []
    parts: list[str] = []
    pos = 0
    for match in EU4_TOKEN_RE.finditer(text):
        if match.start() > pos:
            parts.append(escape(text[pos : match.start()], quote=False))
        idx = len(tokens)
        tokens.append(match.group(0))
        parts.append(f'<ph id="{idx}">{escape(match.group(0), quote=False)}</ph>')
        pos = match.end()
    if pos < len(text):
        parts.append(escape(text[pos:], quote=False))
    return "".join(parts), tokens


def restore_eu4_tokens(xml_text: str, tokens: list[str]) -> str:
    seen: list[int] = []

    def repl(match: re.Match[str]) -> str:
        idx = int(match.group(1))
        if idx < 0 or idx >= len(tokens):
            raise ValueError(f"Unexpected placeholder id={idx}")
        seen.append(idx)
        return tokens[idx]

    restored = unescape(PH_TAG_RE.sub(repl, xml_text))
    if sorted(seen) != list(range(len(tokens))):
        raise ValueError(
            f"DeepL altered EU4 placeholders: expected {list(range(len(tokens)))}, got {seen}"
        )
    return restored


def sanitize_for_paradox_yml(text: str, target_lang: str) -> str:
    cleaned = (
        text.replace("\u202f", " ")
        .replace("\u00a0", " ")
        .replace("\u2011", "-")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", "'")
        .replace("\u201d", "'")
    )
    # Prevent unescaped double quotes inside Paradox YAML string literals.
    cleaned = re.sub(r'(?<!\\)"', "'", cleaned)
    deepl_code, _ = normalize_target_lang(target_lang)
    if deepl_code in LATIN_EU4_TARGETS:
        cleaned.encode("cp1252")
    return cleaned


class UrllibDeepLTransport:
    """Minimal DeepL REST v2 client using Python stdlib urllib."""

    def __init__(self, auth_key: str, timeout: int = 30) -> None:
        self.auth_key = auth_key
        self.timeout = timeout
        self.base_url = (
            "https://api-free.deepl.com/v2"
            if auth_key.endswith(":fx")
            else "https://api.deepl.com/v2"
        )

    def _request(self, endpoint: str, payload: dict | None = None) -> dict:
        url = f"{self.base_url}/{endpoint}"
        headers = {"Authorization": f"DeepL-Auth-Key {self.auth_key}"}
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, ssl.SSLCertVerificationError):
                raise RuntimeError(
                    "Помилка перевірки TLS-сертифіката DeepL API "
                    f"({exc.reason}). Перевірте системний годинник або кореневі сертифікати; "
                    "перевірку сертифікатів у скрипті не вимкнено."
                ) from exc
            raise

    def get_usage(self) -> dict:
        return self._request("usage")

    def translate_batch(
        self,
        texts: Sequence[str],
        target_lang: str,
        source_lang: str | None = "EN",
    ) -> list[str]:
        payload: dict[str, object] = {
            "text": list(texts),
            "target_lang": target_lang,
            "tag_handling": "xml",
            "ignore_tags": ["ph"],
            "preserve_formatting": True,
        }
        if source_lang:
            payload["source_lang"] = source_lang
        data = self._request("translate", payload)
        return [item["text"] for item in data["translations"]]


class SDKDeepLTransport:
    """Adapter around official `deepl.DeepLClient`."""

    def __init__(self, client: object) -> None:
        self.client = client

    def get_usage(self) -> dict:
        usage = self.client.get_usage()
        char_usage = getattr(usage, "character", None)
        return {
            "character_count": getattr(char_usage, "count", None),
            "character_limit": getattr(char_usage, "limit", None),
        }

    def translate_batch(
        self,
        texts: Sequence[str],
        target_lang: str,
        source_lang: str | None = "EN",
    ) -> list[str]:
        kwargs: dict[str, object] = {
            "target_lang": target_lang,
            "tag_handling": "xml",
            "ignore_tags": ["ph"],
            "preserve_formatting": True,
        }
        if source_lang:
            kwargs["source_lang"] = source_lang
        results = self.client.translate_text(list(texts), **kwargs)
        if not isinstance(results, list):
            results = [results]
        return [r.text for r in results]


def build_transport(auth_key: str) -> object:
    try:
        import deepl  # type: ignore[import-not-found]
    except ImportError:
        return UrllibDeepLTransport(auth_key)
    return SDKDeepLTransport(deepl.DeepLClient(auth_key))


def translate_texts(
    texts: Sequence[str],
    target_langs: Sequence[str],
    transport: object,
    source_lang: str | None = "EN",
    batch_size: int = 50,
    for_paradox_yml: bool = False,
) -> dict[str, list[str]]:
    protected = [protect_eu4_tokens(t) for t in texts]
    xml_inputs = [xml for xml, _ in protected]
    out: dict[str, list[str]] = {}

    for lang in target_langs:
        deepl_code, _ = normalize_target_lang(lang)
        translated_all: list[str] = []
        for start in range(0, len(xml_inputs), batch_size):
            chunk_xml = xml_inputs[start : start + batch_size]
            chunk_tokens = [tok for _, tok in protected[start : start + batch_size]]
            raw_results = transport.translate_batch(
                chunk_xml, target_lang=deepl_code, source_lang=source_lang
            )
            if len(raw_results) != len(chunk_xml):
                raise RuntimeError(
                    f"DeepL returned {len(raw_results)} items for {len(chunk_xml)} inputs"
                )
            for raw_xml, toks in zip(raw_results, chunk_tokens):
                restored = restore_eu4_tokens(raw_xml, toks)
                if for_paradox_yml:
                    restored = sanitize_for_paradox_yml(restored, deepl_code)
                translated_all.append(restored)
        out[lang] = translated_all
    return out


def parse_paradox_yml(path: Path) -> tuple[str, list[tuple[str, str, str]]]:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    header = lines[0].strip() if lines else "l_english:"
    entries: list[tuple[str, str, str]] = []
    for line in lines[1:]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = YML_ENTRY_RE.match(line)
        if not match:
            continue
        entries.append((match.group(1), match.group(2) or "0", match.group(3)))
    return header, entries


def render_paradox_yml(
    eu4_lang: str,
    entries: Sequence[tuple[str, str, str]],
    crlf: bool = True,
) -> bytes:
    nl = "\r\n" if crlf else "\n"
    lines = [f"l_{eu4_lang}:"]
    for key, ver, val in entries:
        lines.append(f' {key}:{ver} "{val}"')
    return BOM + (nl.join(lines) + nl).encode("utf-8")


def resolve_target_yml_path(source_path: Path, eu4_lang: str, target_dir: Path | None) -> Path:
    parent = target_dir if target_dir is not None else source_path.parent
    stem = re.sub(r"_l_english\.yml$", "", source_path.name)
    if parent.name == "replace" and not stem.endswith("_content") and stem.endswith("_realm"):
        stem = stem[: -len("_realm")] + "_content"
    return parent / f"{stem}_l_{eu4_lang}.yml"


def translate_yml_file(
    source_path: Path,
    target_langs: Sequence[str],
    transport: object,
    target_dir: Path | None = None,
    keys_filter: set[str] | None = None,
    only_untranslated: bool = False,
    only_missing: bool = False,
    source_lang: str = "EN",
    dry_run: bool = False,
) -> dict[Path, int]:
    _, src_entries = parse_paradox_yml(source_path)
    counts: dict[Path, int] = {}

    for lang in target_langs:
        _, eu4_lang = normalize_target_lang(lang)
        dest_path = resolve_target_yml_path(source_path, eu4_lang, target_dir)
        existing_map: dict[str, tuple[str, str]] = {}
        existing_order: list[str] = []
        if dest_path.is_file():
            _, ex_entries = parse_paradox_yml(dest_path)
            for k, v, txt in ex_entries:
                existing_map[k] = (v, txt)
                existing_order.append(k)

        to_translate: list[tuple[str, str, str]] = []
        for k, v, txt in src_entries:
            if keys_filter and k not in keys_filter:
                continue
            cur = existing_map.get(k)
            if only_missing and cur is not None:
                continue
            if only_untranslated and cur is not None and cur[1] != txt:
                continue
            to_translate.append((k, v, txt))

        counts[dest_path] = len(to_translate)
        if dry_run or not to_translate:
            continue

        translated_map: dict[str, str] = {}
        translated_vals = translate_texts(
            [txt for _, _, txt in to_translate],
            [lang],
            transport,
            source_lang=source_lang,
            for_paradox_yml=True,
        )[lang]
        for (k, _, _), new_txt in zip(to_translate, translated_vals):
            translated_map[k] = new_txt

        merged: list[tuple[str, str, str]] = []
        seen: set[str] = set()
        for k, v, txt in src_entries:
            seen.add(k)
            if k in translated_map:
                merged.append((k, v, translated_map[k]))
            elif k in existing_map:
                merged.append((k, existing_map[k][0], existing_map[k][1]))
            else:
                merged.append((k, v, txt))
        for k in existing_order:
            if k not in seen:
                merged.append((k, existing_map[k][0], existing_map[k][1]))

        if dest_path.parent.name == "replace":
            merged.sort(key=lambda item: item[0].lower())
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_bytes(render_paradox_yml(eu4_lang, merged, crlf=True))

    return counts


def main(argv: Sequence[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage", action="store_true", help="Show DeepL character usage")
    parser.add_argument("--text", help="Translate an ad-hoc string")
    parser.add_argument("--file", type=Path, help="Translate entries from a *_l_english.yml file")
    parser.add_argument("--langs", nargs="+", default=["DE", "ES", "FR", "UK"], help="Target languages")
    parser.add_argument("--source-lang", default="EN", help="DeepL source language (default: EN)")
    parser.add_argument("--target-dir", type=Path, help="Override output directory for --file")
    parser.add_argument("--keys", nargs="+", help="Restrict --file translation to specific keys")
    parser.add_argument("--only-untranslated", action="store_true", help="Translate keys identical to English or missing")
    parser.add_argument("--only-missing", action="store_true", help="Translate only keys missing from destination")
    parser.add_argument("--dry-run", action="store_true", help="Report counts without calling API or writing files")
    args = parser.parse_args(argv)

    if args.file and args.dry_run:
        counts = translate_yml_file(
            args.file,
            args.langs,
            transport=None,
            target_dir=args.target_dir,
            keys_filter=set(args.keys) if args.keys else None,
            only_untranslated=args.only_untranslated,
            only_missing=args.only_missing,
            source_lang=args.source_lang,
            dry_run=True,
        )
        for path, count in counts.items():
            print(f"DRY RUN {path}: {count} key(s)")
        return 0

    auth_key = resolve_auth_key()
    transport = build_transport(auth_key)

    if args.usage:
        print(json.dumps(transport.get_usage(), ensure_ascii=False))
        return 0

    if args.text is not None:
        translated = translate_texts(
            [args.text], args.langs, transport, source_lang=args.source_lang, for_paradox_yml=False
        )
        for lang in args.langs:
            print(f"{lang}: {translated[lang][0]}")
        return 0

    if args.file is not None:
        counts = translate_yml_file(
            args.file,
            args.langs,
            transport=transport,
            target_dir=args.target_dir,
            keys_filter=set(args.keys) if args.keys else None,
            only_untranslated=args.only_untranslated,
            only_missing=args.only_missing,
            source_lang=args.source_lang,
            dry_run=False,
        )
        for path, count in counts.items():
            print(f"WROTE {path}: {count} key(s) translated")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
