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
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    file_path = os.path.join(root, 'data', 'raw', 'merged.csv')
    print(root)
    data = pd.read_csv(file_path)


    # Split Data
    testing_months = [4, 7, 10, 12]
    train, eval, test = preprocess.split(data, testing_months=testing_months)

    # Preprocess

    print(f"train: {len(train)}, eval: {len(eval)}, test: {len(test)}")
    # processed_train = preprocess.feature_engineering_pipeline(train)
    
    processed_eval = preprocess.feature_engineering_pipeline(eval)
    
    processed_test = preprocess.feature_engineering_pipeline(test)

    # Save in .csv file
    # processed_train.to_csv(root + os.path.join('\data', 'processed', 'processed_train.csv'), index=False)
    processed_eval.to_csv(os.path.join(root, 'data', 'processed', 'processed_eval.csv'), index=False)
    processed_test.to_csv(os.path.join(root,'data', 'processed', 'processed_test.csv'), index=False)
