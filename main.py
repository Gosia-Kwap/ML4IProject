import os
import sys
import pandas as pd

sys.path.append(os.getcwd() + "/src/")
from src.load import Load
from src.visualizing import Visualize
from src.preprocessing import Preprocesing
import numpy as np

def main():
    station_ids = ['NL10636', 'NL10639']
    start_time = '2023-09-09T09:00:00'
    end_time = '2024-10-09T09:00:00'

    loader = Load()
    visualize = Visualize()
    preprocess = Preprocesing()

    data = pd.DataFrame()
    for station_id in station_ids:

        # Station's info from api -> in json
        data_station = loader.get_data(station_id, start_time, end_time)
        # Single data frame with all data
        data = pd.concat([data_station, data], ignore_index = True)
    
    # Clean data
    tidy_data = preprocess.clean_data(data)
    #print(tidy_data)

    # Data in csv
    loader.data_to_csv(data, "raw")
    loader.data_to_csv(tidy_data, "processed")

    #visualize.overtime_change(tidy_data)
    
    #visualize.histograms(tidy_data.select_dtypes(include=np.number))

    # Look at features
    #visualize.correlation_matrix(tidy_data, station_ids)

    visualize.a_plot_overtime(tidy_data, station_ids)

if __name__ == "__main__":
    main()