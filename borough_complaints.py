import argparse
import csv
import sys
import polars as pl
from polars import DataFrame
from datetime import datetime, timedelta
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
    end_dt = datetime.strptime(end_date, "%m/%d/%Y") + timedelta(days=1, seconds=-1)

    df = pl.read_csv(input_file, has_header=True, null_values=["Unkno", "Unknown"], schema_overrides={"Incident Zip": pl.Utf8})
    df_date = df.with_columns(pl.col("Created Date").str.strptime(pl.Date, "%m/%d/%Y %I:%M:%S %p").alias("datetime_col"))
    df_filter = df_date.filter((start_dt <= pl.col("datetime_col")) & (pl.col("datetime_col") < end_dt))

    df_group = df_filter.group_by(["Complaint Type", "Borough"]).len()
    df_group.columns = ["complaint type", "borough", "count"]
    # print(df_group.head(10))

    return df_group


def write_results(counts: DataFrame, output_file=None):
    counts.group_by("complaint type")
    if output_file:
        counts.write_csv(output_file)
    else:
        counts.write_csv(sys.stdout)


def main():
    args = parse_args()
    counts = load_and_count(args.input, args.start, args.end)
    write_results(counts, args.output)


if __name__ == "__main__":
    # print(datetime.strptime("12/3/2024", "%m/%d/%Y") + timedelta(days=1, seconds=-1))
    # print(datetime.strptime("12/3/2024 8:30:05 pm", "%m/%d/%Y %I:%M:%S %p"))
    main()