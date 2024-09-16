import requests
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import dateutil 

def data_to_csv(data, type):
    if type == "raw":
        file_path = f'../data/raw/raw_data.csv'
    elif type == "processed":
        file_path = f'../data/processed/processed_data.csv'
        
    data.to_csv(file_path, index=False)

def clean_data(data):
    clean_data = data.pivot_table(
        index = ['timestamp_measured', 'station_number'], 
        columns = 'formula', 
        values = 'value').reset_index()
    
    return clean_data

def get_station_info(station_id, start_time, end_time):

    #this gets all the data of today -3hours :)
    gateway_url = "https://api.luchtmeetnet.nl"

    url = f"{gateway_url}/open_api/measurements?station_number={station_id}&formula=&page=&order_by=timestamp_measured&order_direction=desc&end={end_time}&start={start_time}"

    payload={}
    headers = {}

    # Get data from url
    response = requests.request("GET", url, headers=headers, data=payload)

    # Data collected succesfully
    if response.status_code == 200:
        data = response.json()['data']
        
        print(f"Data successfully retrieved for station {station_id}")
        return data
    else:
        raise TypeError(f"Failed to retrieve data for station ID {station_id}")
   
def fetch_data_in_chunks(station_id, start_time, end_time):
    all_data = []
    current_start = dateutil.parser.parse(start_time)
    end_time = dateutil.parser.parse(end_time)
    while current_start < end_time:
        next_end = min(current_start + timedelta(days=7), end_time)
        data = get_station_info(station_id, current_start.isoformat(), next_end.isoformat())
        all_data.extend(data)
        current_start = next_end + timedelta(days=1)
    return all_data
 
def correlation_matrix(df, station_id):

    plt.figure(figsize=(10, 8 * (len(station_ids)+1)))
    for i, station_id in enumerate(station_ids):
    
        # Current station
        df_station = df[df['station_number'] == station_id]
        pollutants = pd.DataFrame()

        # Select numerical columns
        pollutants = df_station.select_dtypes(include=np.number) 
       
        # Subplot for the current station
        plt.subplot(len(station_ids)+1, 1, i + 1)
        plt.title(f"{station_id}")
        sns.heatmap(pollutants.corr(), annot=True, fmt='.2f')
    
    # Subplot for all the stations
    plt.subplot(len(station_ids) +1, 1, len(station_ids) + 1)
    plt.title("All stations")
    sns.heatmap(df.select_dtypes(include=np.number).corr(), annot=True, fmt='.2f')
        
    plt.tight_layout()  
    plt.show()

def overtime_change(df):
    hourly_mean = df.groupby('timestamp_measured').mean(numeric_only=True).reset_index()

    numeric_cols = hourly_mean.select_dtypes(include=np.number).columns 
    num_plots = len(numeric_cols)

    fig, axes = plt.subplots(num_plots, 1, figsize=(8, 6 * num_plots), sharex=True)

    # Loop through each numeric column and plot in its own subplot
    for i, col in enumerate(numeric_cols):
        axes[i].plot(hourly_mean['timestamp_measured'], hourly_mean[col])
        axes[i].set_title(f"{col} over Time")
        axes[i].set_ylabel(col)

    axes[-1].set_xlabel('timestamp_measured')

    # Save the mean data to a CSV file
    file_path = f'./data/processed/mean_data.csv'
    hourly_mean.to_csv(file_path, index=False)

    # Adjust the layout and show the plot
    plt.tight_layout()
    plt.show()

def histograms(data):
    data.hist(bins=50, figsize=(20,15))
    plt.show()

if __name__ == "__main__":
    # Station IDs of Utrecht
    station_ids = ['NL10636', 'NL10639']
    start_time = '2024-09-09T09:00:00'
    end_time = '2024-09-19T09:00:00'
    

    data = pd.DataFrame()
    for station_id in station_ids:

        # Station's info from api -> in json
        data_station = fetch_data_in_chunks(station_id, start_time, end_time)
        data_station = pd.json_normalize(data_station)

        # Single data frame with all data
        data = pd.concat([data_station, data], ignore_index = True)
    
    # Clean data
    tidy_data = clean_data(data)

    # Data in csv
    #csv_raw_data = data_to_csv(data, "raw")
    csv_processed_data = data_to_csv(tidy_data, "processed")

    #print(tidy_data)
    #overtime_change(tidy_data)
    
    histograms(tidy_data.select_dtypes(include=np.number))

    # Look at features
    #correlation_matrix(tidy_data, station_ids)
    
    
    