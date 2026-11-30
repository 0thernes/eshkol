"""Validate the cutoff-27 census. Optional independent and full replay modes."""
import argparse
import csv
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

from reference import search

HERE = Path(__file__).resolve().parent
BOUND = Fraction(384, 1321)
COLUMNS = ["period", "target", "quota", "prefixes", "right_nodes", "found", "witness"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def target_for(period):
    return 2 * period // 7 + 1


def valid_witness(period, points, target, cutoff=27):
    occupied = set(points)
    if len(points) != target or len(occupied) != target:
        return False
    if any(site < 0 or site >= period for site in occupied):
        return False
    return all(
        (start + step) % period not in occupied or (start + 2 * step) % period not in occupied
        for start in occupied for step in range(1, cutoff + 1)
    )


def check_saved():
    with (HERE / "periods.csv").open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == COLUMNS, "Unexpected CSV header")
        rows = list(reader)

    require(len(rows) == 127, "Expected one decision for each period from 1 through 127")
    for period, row in enumerate(rows, 1):
        target = target_for(period)
        quota = (min(28, period) * target + period - 1) // period
        require(int(row["period"]) == period, f"Missing or out-of-order period {period}")
        require((int(row["target"]), int(row["quota"])) == (target, quota),
                f"Unexpected target or quota at period {period}")
        require(row["found"] == "0" and row["witness"] == "",
                f"Unexpected positive result at period {period}")
        require(int(row["right_nodes"]) >= int(row["prefixes"]) >= 0,
                f"Invalid search counts at period {period}")

    witness = [0, 1, 3, 4, 9, 10, 12, 13]
    require(valid_witness(28, witness, 8), "Invalid period-28 witness")
    require(not valid_witness(28, witness + [2], 9), "Accepted a forbidden progression")
    rounded_out = [p for p in range(117, 128) if Fraction(target_for(p), p) > BOUND]
    require(rounded_out == [119, 120, 123, 126, 127], "Density bound comparison differs")
    require(Fraction(target_for(128), 128) <= BOUND, "Unexpected period-128 bound")
    print("Validated the 127 archived rows and the density-2/7 witness.", flush=True)
    return rows


def replay_cpp(executable, jobs, rows):
    executable = str(executable.resolve(strict=True))

    def run_decision(period):
        result = subprocess.run([executable, str(period), str(period)],
                                check=True, capture_output=True, text=True)
        decisions = list(csv.DictReader(result.stdout.splitlines()))
        require(decisions == [rows[period - 1]], f"Replay differs at period {period}")

    for period, target in [(28, 8), (29, 8), (56, 16), (59, 16)]:
        result = subprocess.run([executable, str(period), str(period), str(target)],
                                check=True, capture_output=True, text=True)
        [row] = csv.DictReader(result.stdout.splitlines())
        witness = [int(site) for site in row["witness"].split()]
        require(row["found"] == "1" and valid_witness(period, witness, target),
                f"Positive control failed at period {period}")

    # Start the largest searches first. Each subprocess holds one period in memory.
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for _ in pool.map(run_decision, range(127, 0, -1)):
            pass
    print("Recomputed all 127 negative decisions and all recorded node counts.", flush=True)


def independent_checks():
    controls = 0
    for period in range(3, 11):
        for cutoff in range(1, min(period, 4) + 1):
            maximum = 0
            for subset in range(1 << period):
                points = [i for i in range(period) if subset >> i & 1]
                if len(points) > maximum and valid_witness(period, points, len(points), cutoff):
                    maximum = len(points)
            for target in range(1, period + 1):
                result = search(period, target, cutoff, max(2, period // 2))
                require(bool(result["found"]) == (target <= maximum),
                        f"Small-model mismatch at period {period}, step {cutoff}, target {target}")
                controls += 1

    for target, expected in [(16, (106960, 78)), (17, (24151, 0))]:
        result = search(59, target, 27, 28, stop_at_witness=False)
        require((result["left_leaves"], result["found"]) == expected,
                f"Independent count differs at period 59 and target {target}")

    selected = [p for p in range(28, 101) if Fraction(target_for(p), p) <= BOUND]
    for period in selected:
        result = search(period, target_for(period), 27, 28)
        require(result["found"] == 0, f"Reference solver found an improvement at {period}")
        print(f"Reference solver finished period {period}.", flush=True)
    print(f"Passed {controls} small models, both period-59 counts, and {len(selected)} selected periods.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", type=Path, help="recompute every row using this compiled C++ executable")
    parser.add_argument("--jobs", type=int, default=1, help="maximum simultaneous C++ searches (default 1)")
    parser.add_argument("--independent", action="store_true", help="also run the slower Python checks")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if args.independent and sys.version_info < (3, 10):
        parser.error("--independent requires Python 3.10 or later")
    rows = check_saved()
    if args.solver:
        replay_cpp(args.solver, args.jobs, rows)
    if args.independent:
        independent_checks()
