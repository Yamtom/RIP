"""Remove known RIP monument duplicates from a copy of an EU4 text save."""

import argparse
import hashlib
from pathlib import Path
import re


PROJECTS = (b"kiev_pechersk_lavra", b"rila_monasteries", b"city_of_sarai")


def block(data, pattern, name):
    matches = list(re.finditer(pattern, data, re.M | re.S))
    if len(matches) != 1:
        raise ValueError(f"Expected one {name}, found {len(matches)}")
    return matches[0]


def repair(data):
    complete_tail = re.search(rb'(?:\n\}|\nchecksum="[a-f0-9]{32}")\s*\Z', data)
    if not data.startswith((b"EU4txt\n", b"EU4txt\r\n")) or not complete_tail:
        raise ValueError("Expected a complete uncompressed EU4 text save")
    catalogue = block(data, rb"^great_projects=\{\r?\n(.*?)^\}", "great projects catalogue")
    provinces = block(data, rb"^provinces=\{\r?\n(.*?)^\}", "provinces section")
    edits = []
    repaired = []
    for project in PROJECTS:
        pattern = rb"^\t" + project + rb"=\{\r?\n(.*?)^\t\}\r?\n"
        records = list(re.finditer(pattern, catalogue[1], re.M | re.S))
        if len(records) < 2:
            continue

        # The duplicate from the shadow definition has no province and never
        # had a build date. Keep the placed record and queued constructions.
        placed = [row for row in records if re.search(rb"(?m)^\t\tprovince=\d+\r?$", row[1])]
        if len(records) != 2 or len(placed) != 1:
            raise ValueError(f"Ambiguous monument records: {project.decode()}")
        primary = placed[0]
        ghost = next(row for row in records if row != primary)
        ghost_tier = re.fullmatch(
            rb"\t\tdevelopment_tier=(\d+)\r?\n\t\tdate_built=1\.1\.1\r?\n"
            rb"\t\tdate_destroyed=1\.1\.1\r?\n", ghost[1],
        )
        tier = re.search(rb"(?m)^\t\tdevelopment_tier=(\d+)\r?$", primary[1])
        province_id = re.search(rb"(?m)^\t\tprovince=(\d+)\r?$", primary[1])[1]
        if not ghost_tier or not tier or int(ghost_tier[1]) > int(tier[1]):
            raise ValueError(f"Possible upgraded or non-placeholder duplicate: {project.decode()}")

        reference = rb'^\t\t\t"' + project + rb'"\r?\n'
        references = list(re.finditer(reference, provinces[1], re.M))
        province = block(
            provinces[1], rb"^-" + province_id + rb"=\{\r?\n(.*?)(?=^-\d+=\{|\Z)",
            f"province {province_id.decode()}",
        )
        project_list = block(
            province[1], rb"^\t\tgreat_projects=\{\r?\n(.*?)^\t\t\}", "province project list",
        )
        local_offset = province.start(1) + project_list.start(1)
        local_end = province.start(1) + project_list.end(1)
        if len(references) not in (1, 2) or not all(local_offset <= row.start() < local_end for row in references):
            raise ValueError(f"Unexpected province references: {project.decode()}")
        if len(references) == 2:
            reference_offset = provinces.start(1)
            edits.append((reference_offset + references[1].start(), reference_offset + references[1].end()))
        edits.append((catalogue.start(1) + ghost.start(), catalogue.start(1) + ghost.end()))
        repaired.append((project.decode(), int(province_id), int(tier[1])))

    for start, end in sorted(edits, reverse=True):
        data = data[:start] + data[end:]
    return data, repaired


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    before = args.source.stat()
    original = args.source.read_bytes()
    after = args.source.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or len(original) != before.st_size:
        parser.error("source changed during capture")
    result, projects = repair(original)
    if not projects:
        parser.error("no known duplicate monuments found")
    if repair(result)[1]:
        raise ValueError("Unexpected incomplete cleanup")
    # Exclusive create keeps the original and any earlier repair untouched.
    with args.destination.open("xb") as output:
        output.write(result)
    for name, province_id, tier in projects:
        print(f"{name}: province {province_id}, tier {tier}, one duplicate removed")
    print(f"source sha256: {hashlib.sha256(original).hexdigest()}")
    print(f"output sha256: {hashlib.sha256(result).hexdigest()}")


if __name__ == "__main__":
    main()
