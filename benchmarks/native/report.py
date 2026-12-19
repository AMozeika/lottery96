"""Summarize paired proof measurements, or replay the published tables."""
import argparse
import csv
import math
import statistics as stats
from pathlib import Path
from tempfile import TemporaryDirectory

PUBLISHED = Path(__file__).resolve().parent.parent
NAMES = ("pol", "pol_c8")
FRESH = ["witness_ms", "prove_ms", "encoding_ms", "total_ms", "verify_ms"]
PRE = ["zkey_bytes", "prove_ms", "prove_with_encoding_ms",
       "verify_with_expansion_ms", "verify_only_ms"]


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def validate(rows, metrics, count):
    if len(rows) != 2 * count:
        raise ValueError(f"Expected {count} complete pairs, got {len(rows)} rows")
    for i, row in enumerate(rows):
        if (int(row["round"]), row["name"]) != (i // 2, NAMES[(i // 2 % 2) ^ (i % 2)]):
            raise ValueError(f"Unexpected pair order at row {i}")
        values = [float(row[k]) for k in metrics]
        if not all(math.isfinite(x) and x >= 0 for x in values):
            raise ValueError(f"Invalid measurement at row {i}")
        if metrics == FRESH:
            if abs(sum(values[:3]) - values[3]) >= 1e-8:
                raise ValueError(f"Inconsistent total at row {i}")
            row["witness_share_pct"] = 100 * values[0] / values[3]


def summarize(rows, path, fresh):
    label = "exponential" if fresh else "paired"
    header = ["metric", "Taylor_median", label + "_median", "change_percent",
              "Taylor_Q1", "Taylor_Q3", label + "_Q1", label + "_Q3"]
    if fresh:
        header += ["exponential_slower_pairs", "median_paired_difference",
                   "paired_sign_95_low", "paired_sign_95_high"]
    else:
        header += ["paired_larger_rounds", "median_pair_difference"]
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        for k in (FRESH + ["witness_share_pct"] if fresh else PRE):
            a, b = [[float(r[k]) for r in rows if r["name"] == name] for name in NAMES]
            x, y = stats.median(a), stats.median(b)
            diffs = sorted(v - u for u, v in zip(a, b))
            numbers = [x, y, 100 * (y / x - 1),
                       *stats.quantiles(a, method="inclusive")[::2],
                       *stats.quantiles(b, method="inclusive")[::2]]
            precision = 6 if fresh else 5
            result = [k, *(round(z, precision) for z in numbers),
                      sum(v > 0 for v in diffs), round(stats.median(diffs), 5)]
            if fresh:
                result += [diffs[21], diffs[38]]
            writer.writerow(result)


def report(folder, replay):
    rows = read((PUBLISHED if replay else folder) / "wruns.csv")
    validate(rows, FRESH, 60)
    summarize(rows, folder / "summary.csv", True)
    combined = []
    saved = read(PUBLISHED / "precomputed-runs.csv") if replay else []
    for i in range(1, 6):
        group = ([r for r in saved if int(r["series"]) == i] if replay
                 else read(folder / ("runs.csv" if i == 1 else f"runs{i}.csv")))
        validate(group, PRE, 12)
        combined.extend({**row, "series": str(i)} for row in group)
    with (folder / "precomputed-runs.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["series", "round", "name", *PRE])
        writer.writeheader()
        writer.writerows(combined)
    summarize(combined, folder / "precomputed.csv", False)
    if replay:
        for name in ("summary.csv", "precomputed-runs.csv", "precomputed.csv"):
            if (PUBLISHED / name).read_text() != (folder / name).read_text():
                raise ValueError(f"Published {name} differs from replay")
            print(name, "matches published data")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--results", type=Path)
    args = parser.parse_args()
    if args.replay:
        with TemporaryDirectory() as temp:
            report(Path(temp), True)
    elif args.results and args.results.resolve() != PUBLISHED:
        report(args.results, False)
    else:
        parser.error("Pass --replay or --results DIRECTORY outside the published tables")
