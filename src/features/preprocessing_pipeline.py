import pandas as pd
import os
import sys
from preprocessing import Preprocessing

# probably not working
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.load_pollution import LoadPollution


if __name__ == "__main__":
    preprocess = Preprocessing()
    load = LoadPollution()
    root = os.path.dirname(os.path.dirname(os.getcwd()))
    print(root)
    data = pd.read_csv(root + '/data/raw/merged.csv')
    # print(data)

    # Get month 

    # Split Data

    # Preprocess + Standardize
    testing_months = [4, 7, 10, 12]
    train, eval, test = preprocess.split(data, testing_months=testing_months)

    print(f"train: {len(train)}, eval: {len(eval)}, test: {len(test)}")
    # feature_engineered_train = preprocess.feature_engineering_pipeline(train)
    # standardized_data = preprocess.standardize(feature_engineered_train)

    # Save in .csv file
    load.data_to_csv(train, "processed", "train_data")
    load.data_to_csv(eval, "processed", "eval_data")
    load.data_to_csv(test, "processed", "test_data")

