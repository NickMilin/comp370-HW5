import pandas as pd
import numpy as np
from datetime import datetime
import json
import os

def parse_311_date(date_str):
    """Parse date from 311 dataset format: '12/31/2024 11:59:38 PM'"""
    try:
        return datetime.strptime(date_str, '%m/%d/%Y %I:%M:%S %p')
    except ValueError:
        return None

def preprocess_dashboard_data():
    print("Reading 2024 data...")
    file_path = os.path.join("data", "311_Service_Requests_2024.csv")
    df = pd.read_csv(file_path)
    
    print(f"Original data shape: {df.shape}")

    # Filter only closed incidents with valid zipcodes
    df = df.dropna(subset=['Incident Zip', 'Closed Date'])
    df = df[df['Closed Date'].notna()]
    df = df[df['Incident Zip'].notna()]
    
    print(f"After removing missing zipcodes/closed dates: {df.shape}")
    
    # Convert dates using your format
    df['Created Date'] = df['Created Date'].apply(parse_311_date)
    df['Closed Date'] = df['Closed Date'].apply(parse_311_date)

    # Remove invalid dates
    df = df[df['Created Date'].notna() & df['Closed Date'].notna()]
    print(f"After removing invalid dates: {df.shape}")
    
    # Remove negative response times and closed before created
    df = df[df['Closed Date'] >= df['Created Date']]
    print(f"After removing negative response times: {df.shape}")
    
    # Calculate response time in hours
    df['response_time_hours'] = (df['Closed Date'] - df['Created Date']).dt.total_seconds() / 3600
    
    # Extract month from created date (since we're measuring when incident was reported)
    df['month'] = df['Created Date'].dt.to_period('M')
    
    # Clean zipcodes - take first 5 digits if longer
    df['Incident Zip'] = df['Incident Zip'].astype(str).str[:5]
    
    # Calculate monthly averages per zipcode
    print("Calculating monthly averages per zipcode...")
    monthly_zipcode_avgs = df.groupby(['Incident Zip', 'month'])['response_time_hours'].mean().reset_index()
    
    # Calculate overall monthly averages
    monthly_overall_avgs = df.groupby('month')['response_time_hours'].mean().reset_index()
    monthly_overall_avgs['Incident Zip'] = 'ALL'
    
    # Combine the data
    combined_data = pd.concat([monthly_zipcode_avgs, monthly_overall_avgs])
    
    # Convert period to string for JSON serialization
    combined_data['month'] = combined_data['month'].astype(str)
    
    # Pivot for easier dashboard loading
    pivot_data = combined_data.pivot_table(
        index='month', 
        columns='Incident Zip', 
        values='response_time_hours'
    ).reset_index()
    
    # Fill NaN values with None for JSON compatibility
    pivot_data = pivot_data.where(pd.notnull(pivot_data), None)
    
    # Save processed data
    pivot_data.to_csv('dashboard_data.csv', index=False)
    print("Saved dashboard_data.csv")
    
    # Also save as JSON for easier loading in Bokeh
    dashboard_json = {
        'months': pivot_data['month'].tolist(),
        'overall_avg': pivot_data['ALL'].tolist(),
        'zipcode_data': {}
    }
    
    for zipcode in pivot_data.columns:
        if zipcode not in ['month', 'ALL'] and zipcode is not None:
            dashboard_json['zipcode_data'][str(zipcode)] = pivot_data[zipcode].tolist()
    
    with open('dashboard_data.json', 'w') as f:
        json.dump(dashboard_json, f, indent=2)
    
    print("Dashboard data pre-processing complete!")
    print(f"Time period: {len(dashboard_json['months'])} months")
    print(f"Unique zipcodes: {len(dashboard_json['zipcode_data'])}")
    print(f"Overall average response times sample: {dashboard_json['overall_avg'][:5]}")

if __name__ == '__main__':
    preprocess_dashboard_data()