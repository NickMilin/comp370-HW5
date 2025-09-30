import argparse
import csv
import sys
from datetime import datetime
from collections import defaultdict


def parse_args():
    parser = argparse.ArgumentParser(description="Counts the number of complaint by type and borough for a given date range")
    # Add arguments
    parser.add_argument('-i', '--input', required=True, help='Input CSV file containing complaint data')
    parser.add_argument('-s', '--start', required=True, help='Start date in MM/DD/YYYY format')
    parser.add_argument('-e', '--end', required=True, help='End date in MM/DD/YYYY format')
    parser.add_argument('-o', '--output', help='Output CSV file (optional, defaults to stdout)')

    return parser.parse_args()


def load_and_count(input_file, start_date, end_date):
    start_dt = datetime.strptime(start_date, "%m/%d/%Y")
    end_dt = datetime.strptime(end_date, "%m/%d/%Y")

    counts = defaultdict(int)

    with open(input_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            created_raw = row.get("Created Date", "").split()[0]  # "MM/DD/YYYY"
            borough = row.get("Borough", "").strip()
            complaint = row.get("Complaint Type", "").strip()

            if not created_raw or not borough or not complaint:
                continue

            try:
                created_dt = datetime.strptime(created_raw, "%m/%d/%Y")
            except ValueError:
                continue

            if start_dt <= created_dt <= end_dt:
                counts[(complaint, borough)] += 1

    return counts


def write_results(counts, output_file=None):
    rows = [["complaint type", "borough", "count"]]
    for (complaint, borough), n in sorted(counts.items()):
        rows.append([complaint, borough, str(n)])

    if output_file:
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(rows)
    else:
        writer = csv.writer(sys.stdout)
        writer.writerows(rows)


def main():
    args = parse_args()
    counts = load_and_count(args.input, args.start, args.end)
    write_results(counts, args.output)


if __name__ == "__main__":
    main()