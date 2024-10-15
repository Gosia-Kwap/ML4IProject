import pandas as pd
import os
import sys
from preprocessing import Preprocessing

# probably not working
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.load_pollution import LoadPollution

def preprocessing_pipeline() -> None:
    """
    This function preprocesses the data and saves it in .csv files.
    
    It first reads the merged data from the raw data folder.
    Then it splits the data into train, eval and test sets.
    It preprocesses the train, eval and test sets by adding lagging features, 
    removing outliers, and performing PCA on the data.
    It then saves the preprocessed data in .csv files in the processed data folder.
    """
    print('Preprocessing Data')
    preprocess_NO2 = Preprocessing(feature_name='NO2')
    preprocess_O3 = Preprocessing(feature_name='O3')
    load = LoadPollution()
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    file_path = os.path.join(root, 'data', 'raw', 'merged.csv')
    data = pd.read_csv(file_path)
    data.index = pd.to_datetime(data['date'])


    # Split Data
    testing_months = [4, 7, 10, 12]
    dataNO2 = data.copy()
    dataO3 = data.copy()
    trainNO2, evalNO2, testNO2 = preprocess_NO2.split(dataNO2)
    trainO3, evalO3, testO3 = preprocess_O3.split(dataO3)
    
    print(len(trainNO2), len(evalNO2), len(testNO2))
    print(len(trainO3), len(evalO3), len(testO3))
    # Preprocess
    trainNO2 = preprocess_NO2.feature_engineering_pipeline(trainNO2, train=True)
    evalNO2 = preprocess_NO2.feature_engineering_pipeline(evalNO2)
    testNO2 = preprocess_NO2.feature_engineering_pipeline(testNO2)
    # Only the months in 'testing_months'
    testNO2 = testNO2.loc[testNO2.index.month.isin(testing_months)]
    
    trainO3 = preprocess_O3.feature_engineering_pipeline(trainO3, train=True)
    evalO3 = preprocess_O3.feature_engineering_pipeline(evalO3)
    testO3 = preprocess_O3.feature_engineering_pipeline(testO3)
    testO3 = testO3.loc[testO3.index.month.isin(testing_months)]    

    # Save in .csv file
    trainNO2.to_csv(root + os.path.join('\data', 'processed', 'trainNO2.csv'), index=True)
    evalNO2.to_csv(root + os.path.join('\data', 'processed', 'evalNO2.csv'), index=True)
    testNO2.to_csv(root + os.path.join('\data', 'processed', 'testNO2.csv'), index=True)
    trainO3.to_csv(root + os.path.join('\data', 'processed', 'trainO3.csv'), index=True)
    evalO3.to_csv(root + os.path.join('\data', 'processed', 'evalO3.csv'), index=True)
    testO3.to_csv(root + os.path.join('\data', 'processed', 'testO3.csv'), index=True)
    print('Data Preprocessed and Saved')


if __name__ == "__main__":
    preprocessing_pipeline()
