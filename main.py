import os
import sys
import pandas as pd

sys.path.append(os.getcwd() + "/src/")
from src.load import Load
from src.preprocessing import Preprocesing
import numpy as np

def main():
    weth_station_id = "260" # De Bilt Utrecht station
    station_ids = ['NL10636', 'NL10639', 'NL10643']
    start_time = '2024-09-09T09:00:00'
    end_time = '2024-10-09T09:00:00'

    
    load = Load()
    preprocess = Preprocesing()

    weather_data = load.get_weather_data(weth_station_id, start_time, end_time)
    
    data = pd.DataFrame()
    for station_id in station_ids:

        # Station's info from api -> in json
        data_station = load.get_pollution_data(station_id, start_time, end_time)
        # Single data frame with all data
        data = pd.concat([data_station, data], ignore_index = True)
    
    # Clean data
    pollution_data = preprocess.clean_data(data)

    #pollution_data=pd.read_csv('data/processed/processed_data.csv')

    # Merge into one dataset
    all_data = load.merge_data(pollution_data, weather_data)
    
    # Data in csv
    #load.data_to_csv(data, "raw")
    #load.data_to_csv(data, "raw")
    #load.data_to_csv(pollution_data, "processed")
    all_data.to_csv('./data/processed/merged/30y_merged.csv', index=False)
    print(all_data)
    processed_data = preprocess.feature_engineering_pipeline(all_data)
    print(processed_data)
    train, eval, test = preprocess.split(processed_data)
    print(train)
    standardized_data = preprocess.standardize(train)
    print(standardized_data)

    # print(processed_data)

if __name__ == "__main__":
    main()