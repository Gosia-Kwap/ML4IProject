import pandas as pd
import os
from preprocessing import Preprocessing

# probably not working
from data.load_weather import LoadWeather


if __name__ == "__main__":
    preprocess = Preprocessing()
    load = LoadWeather()
    root = os.path.dirname(os.path.dirname(os.getcwd()))
    data = pd.read_csv(root + '/data/raw/merge.csv')

    # Get month 

    # Split Data

    # Preprocess + Standardize
    # train, eval, test = preprocess.split(processed_data)
    # standardized_data = preprocess.standardize(train)

    # Save in .csv file
    # load.data_to_csv(train, "processed", "train")

