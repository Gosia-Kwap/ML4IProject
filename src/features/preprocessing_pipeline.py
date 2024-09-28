import pandas as pd
import os
from preprocessing import Preprocessing

# probably not working
# from data.load_weather import LoadWeather


if __name__ == "__main__":
    preprocess = Preprocessing()
    # load = LoadWeather()
    root = os.path.dirname(os.path.dirname(os.getcwd()))
    data = pd.read_csv(root + '//ML for industry//ML4IProject//data//raw//merged.csv')
    # print(data)

    # Get month 

    # Split Data

    # Preprocess + Standardize
    train, eval, test = preprocess.split(data)
    # feature_engineered_train = preprocess.feature_engineering_pipeline(train)
    # standardized_data = preprocess.standardize(feature_engineered_train)

    # Save in .csv file
    # load.data_to_csv(train, "processed", "train")

