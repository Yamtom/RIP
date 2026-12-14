"""Measure defense and mission progress from EU4 text checkpoints."""

import argparse
import hashlib
import json
from pathlib import Path
import re

from measure_campaign_checkpoints import START_LINE, date_tuple, field, provinces, records, section


DATED = rb"\d+\.\d+\.\d+"
MISSION_PREFIXES = {"CHR": ("chr_",), "VLN": ("VLN_", "VOL_")}
DEPENDENCY_TYPES_WITHOUT_OVERLORDSHIP = {"tributary_state", "trade_protectorate"}


def history_values(body, key, depth):
    history = section(body, "history", depth)
    initial = field(history, key, depth + 1)
    values = [("1.1.1", initial)] if initial else []
    assignment = re.compile(
        rb"(?m)^" + b"\t" * (depth + 2) + key.encode() + rb'="?([^"\r\n]+)"?\r?$'
    )
    for date, changes in records(history, DATED, depth + 1):
        matches = assignment.findall(changes)
        if matches:
            values.append((date, matches[-1].decode("cp1252").strip()))
    return sorted(values, key=lambda row: date_tuple(row[0]))


def at_date(changes, at):
    return next((value for date, value in reversed(changes) if date_tuple(date) <= at), None)


def war_partners(data, tag, targets):
    partners = {date: set() for date in targets}
    for _, war in records(data, rb"previous_war|active_war", 0):
        history = section(war, "history", 1)
        if tag.encode() not in history:
            continue
        entries = sorted(records(history, DATED, 2), key=lambda row: date_tuple(row[0]))
        sides = {"attacker": set(), "defender": set()}
        index = 0
        for date in sorted(targets, key=date_tuple):
            while index < len(entries) and date_tuple(entries[index][0]) <= date_tuple(date):
                for action, side, participant in re.findall(
                    rb'(?m)^\t{3}(add|rem)_(attacker|defender)="([A-Z0-9]{3})"', entries[index][1]
                ):
                    faction = sides[side.decode()]
                    if action == b"add":
                        faction.add(participant.decode())
                    else:
                        faction.discard(participant.decode())
                index += 1
            for faction in sides.values():
                if tag in faction:
                    partners[date].update(faction - {tag})
    return {date: sorted(tags) for date, tags in partners.items()}


def replay(data, tag, start, targets, save_date):
    start_key = date_tuple(start)
    losses = []
    territories = {date: [] for date in targets}
    current_provinces = []
    for pid, body in provinces(section(data, "provinces", 0)):
        if field(body, "owner", 2) == tag:
            current_provinces.append(pid)
        owners = history_values(body, "owner", 2)
        if not any(owner == tag for _, owner in owners):
            continue
        previous = at_date(owners, start_key)
        for date, owner in owners:
            if start_key < date_tuple(date) <= date_tuple(save_date):
                if previous == tag and owner != tag:
                    losses.append((date, pid, owner))
                previous = owner
        for date, ids in territories.items():
            if at_date(owners, date_tuple(date)) == tag:
                ids.append(pid)
    losses.sort(key=lambda row: (date_tuple(row[0]), row[1]))
    first_date = losses[0][0] if losses else None
    country = dict(records(section(data, "countries", 0), tag.encode(), 1)).get(tag, b"")
    capitals = history_values(country, "capital", 2)
    partners = war_partners(data, tag, targets)
    capital_moves = []
    previous = at_date(capitals, start_key)
    for date, capital in capitals:
        if start_key < date_tuple(date) and capital != previous:
            capital_moves.append([date, capital])
            previous = capital
    # The save may retain a former capital after annexation.
    checkpoints = {
        date: {
            "provinces": ids,
            "capital": at_date(capitals, date_tuple(date)) if ids else None,
            "war_partners": partners[date],
            "allies": None,
            "overlord": None,
            "own_missions": None,
        }
        for date, ids in territories.items()
    }
    if save_date in checkpoints:
        state = checkpoints[save_date]
        state["provinces"] = current_provinces
        state["capital"] = field(country, "capital", 2) if state["provinces"] else None
        state["allies"] = []
        state["own_missions"] = sorted(
            mission.decode("ascii") for mission in set(
                re.findall(rb'"([A-Za-z0-9_]+)"', section(country, "completed_missions", 2))
            ) if mission.decode("ascii").startswith(MISSION_PREFIXES[tag])
        )
        diplomacy = section(data, "diplomacy", 0)
        for kind, relation in records(diplomacy, rb"alliance|dependency", 1):
            first, second = (field(relation, key, 2) for key in ("first", "second"))
            began = field(relation, "start_date", 2, "1.1.1")
            ended = field(relation, "end_date", 2, "9999.1.1")
            if not date_tuple(began) <= date_tuple(save_date) < date_tuple(ended):
                continue
            if kind == "alliance" and tag in (first, second):
                state["allies"].append(second if tag == first else first)
            elif kind == "dependency" and second == tag:
                subject_type = field(relation, "subject_type", 2)
                if subject_type not in DEPENDENCY_TYPES_WITHOUT_OVERLORDSHIP:
                    state["overlord"] = {"tag": first, "type": subject_type}
        state["allies"].sort()
    return {
        "provinces_lost_on_first_loss_date": [row for row in losses if row[0] == first_date],
        "capital_at_start": at_date(capitals, start_key),
        "capital_records_after_start": capital_moves,
        "checkpoints": checkpoints,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saves", nargs="+", type=Path, help="Checkpoints from one campaign")
    parser.add_argument("--tag", required=True, choices=MISSION_PREFIXES)
    parser.add_argument("--start", required=True, help="Actual lobby start date, YYYY.M.D")
    parser.add_argument("--checkpoints", nargs="+", default=["1465.1.1", "1535.1.1", "1600.1.1"])
    args = parser.parse_args()
    runs = []
    first_seen = {}
    campaign_id = None
    for path in args.saves:
        data = path.read_bytes()
        match = START_LINE.search(data[:8192])
        if not data.startswith(b"EU4txt") or not match:
            parser.error(f"{path}: expected an uncompressed text save with a date")
        save_date = match[1].decode()
        recorded_start = field(data[:65536], "start_date", 0)
        if recorded_start and date_tuple(recorded_start) != date_tuple(args.start):
            parser.error(f"{path}: the save records start {recorded_start}, not {args.start}")
        identifier = field(data[:65536], "campaign_id", 0)
        if len(args.saves) > 1 and (not identifier or (campaign_id and campaign_id != identifier)):
            parser.error(f"{path}: cannot combine saves without a common campaign ID")
        campaign_id = identifier
        if date_tuple(save_date) < date_tuple(args.start):
            parser.error(f"{path}: save predates the supplied start")
        dates = sorted({
            save_date, *(d for d in args.checkpoints if
                         date_tuple(args.start) <= date_tuple(d) <= date_tuple(save_date))
        }, key=date_tuple)
        run = replay(data, args.tag, args.start, dates, save_date)
        run.update(path=str(path), date=save_date, sha256=hashlib.sha256(data).hexdigest())
        runs.append(run)
    runs.sort(key=lambda row: date_tuple(row["date"]))
    for run in runs:
        date = run["date"]
        for mission in run["checkpoints"][date]["own_missions"]:
            first_seen.setdefault(mission, date)
    print(json.dumps({
        "tag": args.tag,
        "start": args.start,
        "campaign_id": campaign_id,
        "first_observed_mission_completions": first_seen,
        "mission_dates_are_first_observation_dates": True,
        "runs": runs,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
