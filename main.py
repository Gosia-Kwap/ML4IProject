import os
import sys
import pandas as pd

sys.path.append(os.getcwd() + "/src/")
from src.load import Load
from src.preprocessing import Preprocessing
import numpy as np

def main():
    weth_station_id = "260" # De Bilt Utrecht station
    station_ids = ['NL10636', 'NL10639', 'NL10643']
    start_time = '2024-09-10T09:00:00'
    end_time = '2024-10-09T09:00:00'

    
    load = Load()
    preprocess = Preprocessing()
    
    weather_data = load.get_weather_data(weth_station_id, start_time, end_time)
    print(weather_data.head())
    data = pd.DataFrame()
    for station_id in station_ids:

        
        data_station = load.get_pollution_data(station_id, start_time, end_time)
        data = pd.concat([data_station, data], ignore_index = True)
    
    # data = pd.read_csv('./data/raw/pollution_30.csv')
    # weather_data = pd.read_csv('./data/raw/weather_30.csv')
    # Clean data
    pollution_data = preprocess.clean_data(data)


    # Merge into one dataset
    all_data = load.merge_data(pollution_data, weather_data)
    
    
    # Feature engineering
    processed_data = preprocess.feature_engineering_pipeline(all_data)

    # Data in csv
    load.data_to_csv(all_data, "raw", "merged")
    load.data_to_csv(weather_data, "raw", "weather")
    load.data_to_csv(data, "raw", "pollution")
    load.data_to_csv(processed_data, "processed")

    # Splitting and normalizing
    train, eval, test = preprocess.split(processed_data)
    standardized_data = preprocess.standardize(train)


if __name__ == "__main__":
    main()