import requests
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

def clean_data(data, station_id):
    df = pd.json_normalize(data)
    df.insert(loc=0, column="station_id", value=station_id)
    df_clean = df.pivot_table(
        index = ['timestamp_measured', 'station_id'], 
        columns = 'formula', 
        values = 'value').reset_index()
    
    return df_clean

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
        df = clean_data(data, station_id)
        
        print(f"Data successfully retrieved for station {station_id}")
        return df
    else:
        raise TypeError(f"Failed to retrieve data for station ID {station_id}")
    
    
def correlation_matrix(df, station_id):

    plt.figure(figsize=(10, 8 * len(station_ids)))
    for i, station_id in enumerate(station_ids):
    
        # Current station
        df_station = df[df['station_id'] == station_id]
        pollutants = pd.DataFrame()
        for col in df_station.columns:
            if col.isupper(): 
                pollutants.insert(len(pollutants.columns), col, df_station[col])

        print(pollutants)
        # Create a subplot for the current station
        plt.subplot(len(station_ids), 1, i + 1)
        plt.title(f"{station_id}")
        sns.heatmap(pollutants.corr(), annot=True, fmt='.2f')
        
    plt.tight_layout()  # Adjust the layout to prevent overlap
    plt.show()

if __name__ == "__main__":
    # Station IDs of Utrecht
    station_ids = ['NL10636', 'NL10639']
    end_time = '2019-09-09T09:00:00'
    start_time = '2019-09-01T09:00:00'

    df_data = pd.DataFrame()
    for station_id in station_ids:

        # Station's info 
        df_station = get_station_info(station_id, start_time, end_time)
        df_data = pd.concat([df_station, df_data], ignore_index = True)
    correlation_matrix(df_data, station_ids)
    print(df_data)
    