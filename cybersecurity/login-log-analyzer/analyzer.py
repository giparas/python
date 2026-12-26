"""Summarize a CSV login log. Run with --help for options."""

import argparse
import csv
from pathlib import Path


def analyze(path, threshold):
    successes = 0
    failed = 0
    skipped = 0
    failures_by_user = {}

    with path.open(encoding="utf-8-sig", newline="") as log:
        reader = csv.DictReader(log, strict=True)
        if not {"username", "result"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV header must include username and result")

        for row in reader:
            username = (row["username"] or "").strip()
            result = (row["result"] or "").strip().lower()
            if None in row or not username or result not in ("success", "failed"):
                skipped += 1
                continue

            print(username, result)
            if result == "success":
                successes += 1
            else:
                failed += 1
                failures_by_user[username] = failures_by_user.get(username, 0) + 1

    print(f"\nLogin attempts: {successes + failed}")
    print(f"Successful: {successes}")
    print(f"Failed: {failed}")
    print(f"Skipped rows: {skipped}")
    print(f"Users with at least {threshold} failed attempts across this file:")
    flagged = [user for user, count in failures_by_user.items() if count >= threshold]
    if not flagged:
        print("  None")
    for user in sorted(flagged):
        print(f"  {user}: {failures_by_user[user]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", type=Path,
                        default=Path(__file__).with_name("logins.csv"),
                        help="CSV file to analyze (default: bundled logins.csv)")
    parser.add_argument("--threshold", type=int, default=3,
                        help="minimum failures per username to flag (default: 3)")
    args = parser.parse_args()
    if args.threshold < 1:
        parser.error("--threshold must be at least 1")
    try:
        analyze(args.log, args.threshold)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not analyze {args.log}: {error}\n")


if __name__ == "__main__":
    main()
