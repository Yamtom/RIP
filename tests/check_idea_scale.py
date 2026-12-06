"""Шкала ідей, монументів і модифікаторів подій не виходить за ванільні межі.

Запуск з кореня мода:  python tests/check_idea_scale.py

Перевіряє чотири шари проти ванілі 1.37.5:
1. Одиночний слот ідей (common/ideas/01_*.txt і zzz_*.txt) <= макс./мін. ванільного слота.
2. Повну суму набору ідей <= макс./мін. суми в 00_country_ideas.txt і zz_group_ideas.txt.
3. Рівні tier_1..tier_3 монументів (common/great_projects/*.txt) <= ванільних монументів
   (або ванільних ідей / event_modifiers і стелі loyalty монументів для ключів поза great_projects).
4. Модифікатори подій (common/event_modifiers/*.txt) через check_event_modifiers().

Штраф не рахується: якщо ваніль має модифікатор лише з одним знаком
(culture_conversion_cost тільки від'ємний), значення з протилежним знаком є
свідомою ціною й не перевіряється. Невідомі ключі, яких немає у ванільних файлах,
вважаються помилкою (FAIL).
"""
import io
import re
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation

from check_event_modifier_scale import check_event_modifiers, load_modifiers
from clausewitz_testlib import ROOT, vanilla_root

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TOKEN = re.compile(r'"[^"]*"|[{}=<>]|[^\s{}=<>"#]+|#[^\n]*')
SKIP_SLOTS = {"trigger", "free", "ai_will_do", "category", "important"}
MONUMENT_TIERS = ("tier_1", "tier_2", "tier_3")
MONUMENT_MOD_BLOCKS = ("province_modifiers", "area_modifier", "region_modifier", "country_modifiers")


def parse(text):
    tokens = [t for t in TOKEN.findall(text) if not t.startswith("#")]
    pos = 0

    def block():
        nonlocal pos
        out = []
        while pos < len(tokens):
            key = tokens[pos]
            if key == "}":
                pos += 1
                return out
            if pos + 1 < len(tokens) and tokens[pos + 1] in ("=", "<", ">"):
                pos += 2
                if pos < len(tokens) and tokens[pos] == "{":
                    pos += 1
                    out.append((key, block()))
                else:
                    out.append((key, tokens[pos] if pos < len(tokens) else None))
                    pos += 1
            else:
                pos += 1
        return out

    return block()


def read(path):
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", "replace")


def modifiers_in_text(text):
    for group, body in parse(text):
        if not isinstance(body, list):
            continue
        for slot, content in body:
            if slot in SKIP_SLOTS or not isinstance(content, list):
                continue
            for name, value in content:
                try:
                    yield group, slot, name, Decimal(value)
                except (TypeError, ValueError, InvalidOperation):
                    pass


def modifiers(path):
    yield from modifiers_in_text(read(path))


def group_totals(entries):
    totals = defaultdict(Decimal)
    for group, slot, name, value in entries:
        totals[group, name] += value
    return totals


def check_totals(entries, limits):
    errors = []
    for (group, name), value in group_totals(entries).items():
        low, high = limits.get(name, (0, 0))
        if value < low < 0 or value > high > 0:
            errors.append(f"{group}: total {name} = {value} outside [{low}, {high}]")
    return errors


def check_text_against_scale(filename, text, top, bottom):
    errors = []
    for group, body in parse(text):
        if not isinstance(body, list):
            continue
        for slot, content in body:
            if slot in SKIP_SLOTS or not isinstance(content, list):
                continue
            for modifier, raw_val in content:
                try:
                    value = float(raw_val)
                except (TypeError, ValueError):
                    continue
                if modifier not in top and modifier not in bottom:
                    errors.append(
                        f"{filename}: {group}.{slot} {modifier} = {value:g}"
                        " (модифікатора немає у ванільних наборах ідей)"
                    )
                    continue
                if value > 0 and top[modifier] > 0 and value > top[modifier]:
                    errors.append(
                        f"{filename}: {group}.{slot} {modifier} = {value:g}"
                        f" > ванільний максимум {top[modifier]:g}"
                    )
                if value < 0 and bottom[modifier] < 0 and value < bottom[modifier]:
                    errors.append(
                        f"{filename}: {group}.{slot} {modifier} = {value:g}"
                        f" < ванільний мінімум {bottom[modifier]:g}"
                    )
    return errors


def check_planted_unknown_and_overscale(top, bottom):
    planted_bad = """
    test_ideas = {
        start = { yearly_authority = 0.15 }
        slot_1 = { discipline = 0.1 }
    }
    """
    errs = check_text_against_scale("planted_bad.txt", planted_bad, top, bottom)
    assert any("yearly_authority" in e for e in errs), errs
    assert any("discipline" in e for e in errs), errs

    planted_ok = """
    test_ideas = {
        start = { siege_ability = -0.15 }
        slot_1 = { culture_conversion_cost = 0.5 }
    }
    """
    ok_errs = check_text_against_scale("planted_ok.txt", planted_ok, top, bottom)
    assert not ok_errs, ok_errs


def monument_modifiers_in_text(text):
    for monument, body in parse(text):
        if not isinstance(body, list):
            continue
        for tier, tier_body in body:
            if tier not in MONUMENT_TIERS or not isinstance(tier_body, list):
                continue
            for block_name, mod_body in tier_body:
                if block_name not in MONUMENT_MOD_BLOCKS or not isinstance(mod_body, list):
                    continue
                for modifier, raw_val in mod_body:
                    try:
                        yield monument, f"{tier}.{block_name}", modifier, float(raw_val)
                    except (TypeError, ValueError):
                        pass


def check_monument_text(filename, text, top, bottom, fb_top=None, fb_bottom=None, max_loyalty=0.0):
    errors = []
    fb_top = fb_top or {}
    fb_bottom = fb_bottom or {}
    for monument, loc, modifier, value in monument_modifiers_in_text(text):
        if modifier in top or modifier in bottom:
            hi, lo, label = top[modifier], bottom[modifier], "ванільний максимум монумента"
            lo_label = "ванільний мінімум монумента"
        elif modifier in fb_top or modifier in fb_bottom:
            hi = max(fb_top.get(modifier, 0.0), max_loyalty if modifier.endswith("_loyalty_modifier") else 0.0)
            lo = fb_bottom.get(modifier, 0.0)
            label = "ванільний резервний максимум"
            lo_label = "ванільний резервний мінімум"
        else:
            errors.append(
                f"{filename}: {monument}.{loc} {modifier} = {value:g}"
                " (модифікатора немає у ванільних файлах)"
            )
            continue
        if value > 0 and hi > 0 and value > hi + 1e-9:
            errors.append(f"{filename}: {monument}.{loc} {modifier} = {value:g} > {label} {hi:g}")
        if value < 0 and lo < 0 and value < lo - 1e-9:
            errors.append(f"{filename}: {monument}.{loc} {modifier} = {value:g} < {lo_label} {lo:g}")
    return errors


def check_monument_scale(vanilla, mod_gp_dir, idea_top=None, idea_bottom=None):
    gp_top = defaultdict(float)
    gp_bottom = defaultdict(float)
    for path in sorted((vanilla / "common" / "great_projects").glob("*.txt")):
        for _, _, modifier, value in monument_modifiers_in_text(read(path)):
            gp_top[modifier] = max(gp_top[modifier], value)
            gp_bottom[modifier] = min(gp_bottom[modifier], value)

    fb_top = defaultdict(float, idea_top or {})
    fb_bottom = defaultdict(float, idea_bottom or {})
    for _, values in load_modifiers(vanilla / "common" / "event_modifiers").values():
        for modifier, value in values.items():
            if value > 0:
                fb_top[modifier] = max(fb_top[modifier], value)
            elif value < 0:
                fb_bottom[modifier] = min(fb_bottom[modifier], value)
    max_loyalty = max((v for k, v in gp_top.items() if k.endswith("_loyalty_modifier")), default=0.0)

    planted_bad = """
    test_monument = {
        tier_3 = {
            country_modifiers = {
                discipline = 0.25
                bogus_monument_mod = 0.1
            }
        }
    }
    """
    planted_errs = check_monument_text(
        "planted_monument.txt", planted_bad, gp_top, gp_bottom, fb_top, fb_bottom, max_loyalty
    )
    assert any("discipline" in e for e in planted_errs), planted_errs
    assert any("bogus_monument_mod" in e for e in planted_errs), planted_errs

    errors = []
    gp_files = sorted(mod_gp_dir.glob("*.txt"))
    for path in gp_files:
        errors.extend(check_monument_text(path.name, read(path), gp_top, gp_bottom, fb_top, fb_bottom, max_loyalty))
    return errors, len(gp_files)


def main():
    vanilla = vanilla_root()
    if vanilla is None:
        print("SKIP: no EU4 1.37.5 install, nothing to measure the idea scale against")
        return 0

    top = defaultdict(float)
    bottom = defaultdict(float)
    limits = {}
    for name in ("00_country_ideas.txt", "zz_group_ideas.txt"):
        entries = list(modifiers(vanilla / "common" / "ideas" / name))
        for (_, modifier), total in group_totals(entries).items():
            low, high = limits.get(modifier, (0, 0))
            limits[modifier] = min(low, total), max(high, total)
        for _, _, modifier, value in entries:
            value = float(value)
            top[modifier] = max(top[modifier], value)
            bottom[modifier] = min(bottom[modifier], value)

    check_planted_unknown_and_overscale(top, bottom)
    stacked = "test = { start = { discipline = 0.05 } bonus = { discipline = 0.05 } }"
    assert check_totals(modifiers_in_text(stacked), {"discipline": (0, Decimal("0.05"))})

    files = sorted((ROOT / "common" / "ideas").glob("01_*.txt"))
    files += sorted((ROOT / "common" / "ideas").glob("zzz_*.txt"))
    errors = []
    for path in files:
        errors.extend(check_text_against_scale(path.name, read(path), top, bottom))
        errors.extend(check_totals(modifiers(path), limits))

    monument_errors, gp_count = check_monument_scale(vanilla, ROOT / "common" / "great_projects", top, bottom)
    errors.extend(monument_errors)
    em_errors, em_count = check_event_modifiers(vanilla)
    errors.extend(em_errors)

    for line in errors:
        print("FAIL:", line)
    if errors:
        return 1
    print(
        f"PASS: {len(files)} файлів ідей (слоти й суми), {gp_count} файлів монументів "
        f"і {em_count} модифікаторів подій у межах ванільної шкали"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
