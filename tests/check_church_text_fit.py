"""Check Union and province panel text against installed EU4 bitmap fonts."""
from functools import lru_cache
import re

from clausewitz_testlib import ROOT, vanilla_root
from church_testlib import parse


def children(entries):
    for kind, body in entries:
        if isinstance(body, list):
            yield kind, dict(body)
            yield from children(body)


def main():
    game = vanilla_root()
    if not game:
        print("SKIP: church font metrics require an EU4 installation")
        return
    fields = {}
    for file in ("provinceview.gui", "countryreligionview.gui"):
        tree = parse((ROOT / "interface" / file).read_text(encoding="utf-8"))
        for kind, field in children(tree):
            if kind == "instantTextBoxType" and field.get("text", "").startswith("rip_church_"):
                fields[field["name"]] = field
    assert "rip_church_rite_note" in fields
    fonts = {}
    for font in {field["font"] for field in fields.values()}:
        data = (game / "gfx/fonts" / (font + ".fnt")).read_text(encoding="latin1")
        fonts[font] = (int(re.search(r"lineHeight=(\d+)", data)[1]),
                       {int(k): int(v) for k, v in re.findall(r"char\s+id=(\d+).*?xadvance=(-?\d+)", data)})
    alternatives = {}
    for path in (ROOT / "customizable_localization").glob("*church*.txt"):
        for kind, body in parse(path.read_text(encoding="utf-8")):
            if kind == "defined_text":
                alternatives[dict(body)["name"]] = [dict(row)["localisation_key"] for k,row in body if k == "text"]
    errors = []
    for lang in ("english", "french", "german", "spanish"):
        strings = {}
        for path in (ROOT / "localisation/replace").glob(f"*church*_l_{lang}.yml"):
            strings.update(re.findall(r'^ (\w+):\d* "(.*)"$', path.read_text(encoding="utf-8-sig"), re.M))
        for name, field in fields.items():
            line, advance = fonts[field["font"]]
            width, height = int(field["maxWidth"]), int(field["maxHeight"])
            def pixels(text):
                return sum(advance.get(ord(c), 8) for c in text)
            @lru_cache(None)
            def expand(key):
                text = re.sub(r"§.", "", strings.get(key, key))
                text = re.sub(r"\$(\w+)\$", lambda m: expand(m[1]), text)
                return re.sub(r"\[Root\.(\w+)\]", lambda m: max(
                    (expand(k) for k in alternatives.get(m[1], [])), key=pixels, default="99"), text)
            value = re.sub(r"\[[^\]]+\.GetName\]", "Commonwealth", expand(field["text"]))
            rows = []
            for paragraph in value.split(r"\n"):
                current = ""
                for word in paragraph.split():
                    candidate = (current + " " + word).strip()
                    if current and pixels(candidate) > width:
                        rows.append(current)
                        current = word
                    else:
                        current = candidate
                rows.append(current)
            if len(rows)*line > height or max(map(pixels, rows)) > width:
                errors.append(f"{lang} {name}: {len(rows)} × {line} in {width} × {height}: {value}")
    assert not errors, "\n" + "\n".join(errors)
    print(f"PASS: {len(fields)} church text fields in four languages")


if __name__ == "__main__":
    main()
