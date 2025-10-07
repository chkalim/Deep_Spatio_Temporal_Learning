import pandas as pd
from queue import Queue
from threading import Thread
import cdsapi
from time import time
import datetime
import os
import shutil
import numpy as np
from datetime import timedelta

# Initialize the CDS API client
c = cdsapi.Client()
hour_early=6
folder_path = 'pressure_level/6h' 
# Path to the CSV file containing your data
file_path = 'updated_multi_label_hazard_dataset.csv'  # Update this path as needed

# Load the data
df = pd.read_csv(file_path)


# Ensure 'event_date' is treated as a datetime object
df['event_date'] = pd.to_datetime(df['declaration_date'])


# df['event_date'] = df['declaration_date'].apply(lambda x: x.replace(minute=0))


# Subtract one hour from 'event_date' and check if it's being subtracted correctly
df['new_date'] = df['event_date'] - timedelta(hours=hour_early)


# Split event_date into date and time
df['date'] = df['new_date'].dt.date
df['time'] = df['new_date'].dt.time



# Directly extract day, month, and year from 'event_date'
df['day'] = df['new_date'].dt.day
df['month'] = df['new_date'].dt.month
df['year'] = df['new_date'].dt.year

# print(df['day'] )
# print(df['month'] )
# print(df['year'] )
# print("Running...")
# exit()


# # Check the resulting DataFrame
# print(df[['event_date', 'date', 'day', 'month', 'year','time']])


# Function to wrap longitude to 0-360 degrees
def rewrap(x):
    return np.mod(x, 360.0) 
count=0

# Iterate over each row to extract relevant data and download files
for index, row in df.iterrows():
    data_day = row['day']
    data_month = row['month']
    data_year = row['year']
    data_id = row['disaster_number']
    # print(data_day)
    # print(data_month)
    # print(data_year)

    # Skip ids below 34
    # if data_id < 34:
    #     continue

    
    
    
    # Construct the file path (assuming files are saved with data_id as part of the name)
    file_name = f"{data_id}.zip"  # Adjust the naming pattern if necessary
    file_path = os.path.join(folder_path, file_name)
    # print(file_path)
    # exit()
    
    # Check if the file with the current data_id exists in the folder
    if os.path.exists(file_path):
        print(f"file already exists {data_id}")
        continue  # If the file exists, skip to the next iteration
        
    print(f"downloading {data_id}")
    
    # Get latitude and rewrap longitude
    # lat = row['latitude']
    # temp_long = row['longitude']
    # long = rewrap(temp_long)
    
    # Ensure day and month are two digits
    data_day = f"{data_day:02d}"
    data_month = f"{data_month:02d}"
    if(int(data_day)<10):
        data_day='0'+data_day
    if(int(data_month)<10):
        data_month='0'+data_month
    data_day = int(data_day)
    data_month = int(data_month)
    data_year = int(data_year)
    
    
    # Set hour to 00:00
    hours = str(row['time'])
   
    # Calculate the north, south, east, and west boundaries
    north = 50.0
    south = 25.0
    east = -66.0
    west = -125.0

    # Define the file name based on date, time, and id
    # name = f"{data_year}_{data_month}_{data_day}_{hours}_{data_id}"
    print(data_id)
   
    GRID = [1, 1]
    
    # Define the filename for the download
    filename = f"{folder_path}/{data_id}.zip"
    if os.path.isfile(filename):
        print("File already exists:", filename)
    else:
        # Make a request to CDSAPI for the specified variables and area
        c.retrieve(
            "reanalysis-era5-pressure-levels",
            {
                'product_type': ["reanalysis"],
                'variable': [
                    "relative_humidity",
                    "specific_humidity",
                    "temperature",
                    "u_component_of_wind",
                    "v_component_of_wind",
                    "vertical_velocity"
                ],
                'pressure_level': '850',
                'year': str(data_year),
                'month': str(data_month),
                'day': str(data_day),
                'time': hours,
                'download_format': "zip",
                'area': [
                    north, west, south, east  # Order is north, west, south, east
                ],
                'grid': GRID,
            },
            filename
        )

