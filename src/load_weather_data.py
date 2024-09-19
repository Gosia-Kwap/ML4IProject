import pandas as pd
import requests
import io
from datetime import date, timedelta, datetime
import os
import sys
import pandas as pd

sys.path.append(os.getcwd() + "ML4IProject/src/")
from load import Load
from preprocessing import Preprocesing

def is_numeric_line(line):
        parts = line.split(',')
        return all(part.strip().replace('.', '', 1).isdigit() for part in parts if part.strip())


def txt_to_df(txt_file):
    start_idx = None
    lines = txt_file.splitlines()

    for i, line in enumerate(lines):
        if is_numeric_line(line):
            start_idx = i - 1
            break
    df = pd.read_csv(io.StringIO("\n".join(lines[start_idx:])), sep=',')

    return df

def get_weather_info(station_id, start_date, end_date):

    url = "https://www.daggegevens.knmi.nl/klimatologie/daggegevens"

    # start_date_str = start_date.strftime('%Y%m%d')
    start_date_str = datetime.fromisoformat(start_date).strftime('%Y-%m-%d')
    end_date_str =  datetime.fromisoformat(end_date).strftime('%Y-%m-%d')
    
    params = {
        'start': start_date_str,      
        'end': end_date_str,          
        'vars': 'ALL',          
        'stns': station_id,           
        'fmt': 'csv',                 
    }

    response = requests.post(url, data=params)

    if response.status_code == 200:
        print(f"Data successfully retrieved for station {station_id} from {start_date_str} to {end_date_str}")        
        df = txt_to_df(response.text)
        return df
    else:
        raise KeyError(f"Failed to retrieve data: {response.status_code}")

def merge_data(pollution_data, weather_data):
    df_pollution = pollution_data.groupby('timestamp_measured').mean(numeric_only=True).reset_index()
    df_pollution['timestamp_measured'] = pd.to_datetime(df_pollution['timestamp_measured'])

    pollution_daily_mean = df_pollution.groupby(pd.Grouper(key='timestamp_measured', freq='D')).mean().reset_index()

    pollution_daily_mean['date'] = pd.to_datetime(pollution_daily_mean['timestamp_measured']).dt.date
    
    weather_data['date'] = pd.to_datetime(weather_data['YYYYMMDD'], format='%Y%m%d').dt.date
   
    merged_df = pd.merge(pollution_daily_mean, weather_data, on='date', how='inner')
    return merged_df

        


def main():
    weth_station_id = "260" # De Bilt Utrecht station
    poll_station_ids = ['NL10636', 'NL10639']
    start_time = '2020-09-09T09:00:00'
    end_time = '2024-09-09T09:00:00'

    loader = Load()
    preprocess = Preprocesing()
    
    weather_data = get_weather_info(weth_station_id, start_time, end_time)

    data = pd.DataFrame()
    for station_id in poll_station_ids:
        # Station's info from api -> in json
        data_station = loader.get_data(station_id, start_time, end_time)
        # Single data frame with all data
        data = pd.concat([data_station, data], ignore_index = True)
    
    # Clean data
    pollution_data = preprocess.clean_data(data)
    print(pollution_data)
    print(weather_data)
    
    all_data = merge_data(pollution_data, weather_data)
    all_data.to_csv('./data/processed/merged/merged.csv', index=False)
    


if __name__ == "__main__":
    main()
