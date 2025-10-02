from bokeh.io import curdoc
from bokeh.layouts import column, row
from bokeh.models import ColumnDataSource, Select, HoverTool, Div, Dropdown
from bokeh.plotting import figure
import pandas as pd
import json
import os

file_path = os.path.join("data", "dashboard_data.csv")

try:
    df = pd.read_csv(file_path, na_values=["", " ", "NA", "NaN"])
    df = df.where(pd.notnull(df), 0)
except FileNotFoundError:
    print("Error: dashboard_data.csv not found. Run preprocess_dashboard.py first.")
    exit(1)



months = df['Month'].tolist()
overall_avg = df['ALL'].tolist()
available_zipcodes = [col for col in df.columns if col not in ['Month', 'ALL']]
zipcode_data = {zip: df[zip].tolist() for zip in available_zipcodes}

print(f"Loaded data: {len(months)} months, {len(available_zipcodes)} zipcodes")

# Create data sources
source_all = ColumnDataSource(data=dict(
    months=months, 
    response_time=overall_avg,
    label=["All Zipcodes"] * len(months)
))

source_zip1 = ColumnDataSource(data=dict(
    months=months, 
    response_time=[None] * len(months),
    label=["Zipcode 1"] * len(months)
))

source_zip2 = ColumnDataSource(data=dict(
    months=months, 
    response_time=[None] * len(months),
    label=["Zipcode 2"] * len(months)
))


# Create title
title_div = Div(
    text="<h1>NYC 311 Response Time Analysis - 2024</h1>"
    "<p>Compare monthly average response times (in hours) across zipcodes</p>",
    width=800
)

# Create plot
plot = figure(
    title="Monthly Average Response Time (Create to Close)",
    x_axis_label="Month",
    y_axis_label="Response Time (Hours)",
    x_range=months,
    height=500,
    width=800,
    tools="pan,wheel_zoom,box_zoom,reset,save"
)

# Add lines with distinct colors and styles
line_all = plot.line(
    x='months', y='response_time', source=source_all,
    line_width=3, color='blue', legend_label='All Zipcodes',
    line_dash="solid", alpha=0.8
)

line_zip1 = plot.line(
    x='months', y='response_time', source=source_zip1,
    line_width=2, color='red', legend_label='Zipcode 1',
    line_dash="solid", alpha=0.8
)

line_zip2 = plot.line(
    x='months', y='response_time', source=source_zip2,
    line_width=2, color='green', legend_label='Zipcode 2', 
    line_dash="solid", alpha=0.8
)

# Add circles for data points
circle_all = plot.scatter(
    x='months', y='response_time', source=source_all, 
    size=6, color='blue', alpha=0.6
)
circle_zip1 = plot.scatter(
    x='months', y='response_time', source=source_zip1, 
    size=5, color='red', alpha=0.6
)
circle_zip2 = plot.scatter(
    x='months', y='response_time', source=source_zip2, 
    size=5, color='green', alpha=0.6
)

# Add hover tool
hover = HoverTool(
    tooltips=[
        ("Series", "@label"),
        ("Month", "@months"),
        ("Response Time", "@response_time{0.0} hours")
    ],
    mode='vline'
)
plot.add_tools(hover)

# Configure legend
plot.legend.location = "top_left"
plot.legend.click_policy = "hide"
plot.legend.label_text_font_size = "10pt"

# Style the plot
plot.title.text_font_size = "12pt"
plot.xaxis.axis_label_text_font_size = "12pt"
plot.yaxis.axis_label_text_font_size = "12pt"

# Update functions
def update_zipcode1(event):
    new_zipcode = event.item
    if new_zipcode in zipcode_data:
        response_times = zipcode_data[new_zipcode]
        source_zip1.data = dict(
            months=months,
            response_time=response_times,
            label=[f'Zipcode {new_zipcode}'] * len(months)
        )
        zipcode1_dropdown.label = str(new_zipcode)
    else:
        source_zip1.data = dict(
            months=months, 
            response_time=[None] * len(months),
            label=["Zipcode 1"] * len(months)
        )

    
    
def update_zipcode2(event):
    new_zipcode = event.item
    if new_zipcode in zipcode_data:
        response_times = zipcode_data[new_zipcode]
        source_zip2.data = dict(
            months=months,
            response_time=response_times,
            label=[f'Zipcode {new_zipcode}'] * len(months)
        )
        zipcode2_dropdown.label = str(new_zipcode)
    else:
        source_zip2.data = dict(
            months=months, 
            response_time=[None] * len(months),
            label=["Zipcode 2"] * len(months)
        )

menu = [(str(zip), str(zip)) for zip in available_zipcodes]

# Create dropdowns
zipcode1_dropdown = Dropdown(
    label="Select Zipcode 1:", 
    menu=menu,
    width=200
)

zipcode2_dropdown = Dropdown(
    label="Select Zipcode 2:", 
    menu=menu,
    width=200
)

# Connect callbacks
zipcode1_dropdown.on_event("menu_item_click", update_zipcode1)
zipcode2_dropdown.on_event("menu_item_click", update_zipcode2)

# Create layout
controls = row(zipcode1_dropdown, zipcode2_dropdown)
layout = column(title_div, controls, plot)

# Add to document
curdoc().add_root(layout)
curdoc().title = "NYC 311 Response Time Dashboard - 2024"