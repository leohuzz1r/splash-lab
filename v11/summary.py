"""Recompute V11 statistics directly from results.csv with Python's standard library."""

import csv
import math
from pathlib import Path
from statistics import median

CASES = range(1, 151)
SHEETS = range(3)


def validate(rows):
    """Index by paired case and sheet count, rejecting missing or inconsistent runs."""
    runs = {}
    for row in rows:
        c, n = key = int(row["case"]), int(row["sheets"])
        if c not in CASES or n not in SHEETS or key in runs:
            raise ValueError(f"Unknown or duplicate case/sheets {key}")
        for field in ("radius", "offset", "water_peak", "archive_peak", "min_gap"):
            if not math.isfinite(float(row[field])):
                raise ValueError(f"Non-finite {field} at {key}")
        if float(row["paper_center"]) != (0, 0, 6)[n]:
            raise ValueError(f"Unexpected paper position at {key}")
        hit = int(row["hit"])
        first = int(row["first_step"])
        count = int(row["max_contacts"])
        if not ((hit == 0 and first == -1 and count == 0)
                or (hit == 1 and 0 <= first < 340 and count > 0)):
            raise ValueError(f"Inconsistent contact data at {key}")
        runs[key] = row

    for c in CASES:
        if any((c, n) not in runs for n in SHEETS):
            raise ValueError(f"Incomplete triplet at case {c}")
        for field in ("radius", "offset"):
            if len({float(runs[c, n][field]) for n in SHEETS}) != 1:
                raise ValueError(f"Unpaired {field} at case {c}")
    return runs


def report(runs):
    print(f"{len(CASES)} matched cases, {len(runs)} simulations")
    print("sheets   median_mm   hits   lower_than_bare   archive_lower   hit_cases")
    for n in SHEETS:
        peaks = [float(runs[c, n]["water_peak"]) for c in CASES]
        hits = [str(c) for c in CASES if int(runs[c, n]["hit"])]

        def lower(field):
            if n == 0:
                return "-"
            return sum(float(runs[c, n][field]) < float(runs[c, 0][field]) for c in CASES)

        print(f"{n:6}   {median(peaks):9.1f}   {len(hits):4}   "
              f"{lower('water_peak'):>15}   {lower('archive_peak'):>13}   "
              f"{', '.join(hits) or '-'}")


if __name__ == "__main__":
    with Path(__file__).with_name("results.csv").open(encoding="utf-8-sig", newline="") as f:
        report(validate(csv.DictReader(f)))
