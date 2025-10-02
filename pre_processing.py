import pandas as pd
import numpy as np
from datetime import datetime
import polars as pl
import polars.selectors as cs
import json
import os


def preprocess_dashboard_data():
    print("Reading 2024 data...")
    file_path = os.path.join("data", "311_Service_Requests_2024.csv")
    df = pl.read_csv(file_path, has_header=True, null_values=["Unkno", "Unknown"], schema_overrides={"Incident Zip": pl.Utf8})
    
    print(f"Original data shape: {df.shape}")
    df = df.select(["Created Date", "Closed Date", "Incident Zip"])
    print(f"Data after selecting columns we need: {df.shape}")
    df = df.drop_nans().drop_nulls()
    print(f"After removing missing zipcodes/dates: {df.shape}")

    df_date = df.with_columns(cs.contains("Date").str.to_datetime("%m/%d/%Y %I:%M:%S %p"))
    df_filter = df_date.filter(pl.col("Created Date") < pl.col("Closed Date"))
    print(f"After removing invalid dates: {df_filter.shape}")

    # Calculate closed date
    df_filter = df_filter.with_columns((pl.col("Closed Date") - pl.col("Created Date")).alias("Time Difference"))
    df_filter = df_filter.with_columns((pl.col("Time Difference").dt.total_hours()).alias("Hours Difference"))
    df_filter = df_filter.with_columns((pl.col("Closed Date").dt.month()).alias("Month"))


    zip_monthly_grouped = df_filter.group_by(["Incident Zip", "Month"]).agg(
        pl.col("Hours Difference").mean().alias("avg_reponse_time")).sort(["Incident Zip", "Month"])
    
    monthly_overall_average = df_filter.group_by("Month").agg(
        pl.col("Hours Difference").mean().alias("avg_reponse_time")).with_columns(pl.lit("ALL").alias("Incident Zip"))

    monthly_overall_average = monthly_overall_average.select(["Incident Zip", "Month", "avg_reponse_time"])
    combined_data = pl.concat([zip_monthly_grouped, monthly_overall_average])
    
    pivot_data = combined_data.pivot("Incident Zip",
        values="avg_reponse_time",
        index="Month",
    ).sort("Month")

    pivot_data = pivot_data.with_columns(
        ("2024-" + pl.col("Month").cast(pl.Utf8)).alias("Month")
    )

    print(pivot_data)

    # Save data to csv
    pivot_data.write_csv('dashboard_data.csv')

if __name__ == '__main__':
    preprocess_dashboard_data()