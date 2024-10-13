import pandas as pd
import os
import sys
from preprocessing import Preprocessing

# probably not working
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.load_pollution import LoadPollution

def preprocessing_pipeline():
    print('Preprocessing Data')
    preprocess = Preprocessing()
    load = LoadPollution()
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    file_path = os.path.join(root, 'data', 'raw', 'merged.csv')
    data = pd.read_csv(file_path)
    data.index = pd.to_datetime(data['date'])


    # Split Data
    testing_months = [4, 7, 10, 12]
    dataNO2 = data.copy()
    dataO3 = data.copy()
    trainNO2, evalNO2, testNO2 = preprocess.split(dataNO2)
    trainO3, evalO3, testO3 = preprocess.split(dataO3)
    
    print(len(trainNO2), len(evalNO2), len(testNO2))
    print(len(trainO3), len(evalO3), len(testO3))
    # Preprocess
    trainNO2 = preprocess.feature_engineering_pipeline(trainNO2, feature='NO2')
    evalNO2 = preprocess.feature_engineering_pipeline(evalNO2, feature='NO2')
    testNO2 = preprocess.feature_engineering_pipeline(testNO2, feature='NO2')
    # Only the months in 'testing_months'
    testNO2 = testNO2.loc[testNO2.index.month.isin(testing_months)]
    
    trainO3 = preprocess.feature_engineering_pipeline(trainO3, feature='O3')
    evalO3 = preprocess.feature_engineering_pipeline(evalO3, feature='O3')
    testO3 = preprocess.feature_engineering_pipeline(testO3, feature='O3')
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
    print('Preprocessing Data')
    preprocess = Preprocessing()
    load = LoadPollution()
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    file_path = os.path.join(root, 'data', 'raw', 'merged.csv')
    data = pd.read_csv(file_path)
    data.index = pd.to_datetime(data['date'])


    # Split Data
    testing_months = [4, 7, 10, 12]
    dataNO2 = data.copy()
    dataO3 = data.copy()
    trainNO2, evalNO2, testNO2 = preprocess.split(dataNO2)
    trainO3, evalO3, testO3 = preprocess.split(dataO3)
    
    print(len(trainNO2), len(evalNO2), len(testNO2))
    print(len(trainO3), len(evalO3), len(testO3))
    # Preprocess
    trainNO2 = preprocess.feature_engineering_pipeline(trainNO2, feature='NO2')
    evalNO2 = preprocess.feature_engineering_pipeline(evalNO2, feature='NO2')
    testNO2 = preprocess.feature_engineering_pipeline(testNO2, feature='NO2')
    # Only the months in 'testing_months'
    testNO2 = testNO2.loc[testNO2.index.month.isin(testing_months)]
    
    trainO3 = preprocess.feature_engineering_pipeline(trainO3, feature='O3')
    evalO3 = preprocess.feature_engineering_pipeline(evalO3, feature='O3')
    testO3 = preprocess.feature_engineering_pipeline(testO3, feature='O3')
    testO3 = testO3.loc[testO3.index.month.isin(testing_months)]    

    # # Save in .csv file
    # trainNO2.to_csv(root + os.path.join('\data', 'processed', 'trainNO2.csv'), index=True)
    # evalNO2.to_csv(root + os.path.join('\data', 'processed', 'evalNO2.csv'), index=True)
    # testNO2.to_csv(root + os.path.join('\data', 'processed', 'testNO2.csv'), index=True)
    # trainO3.to_csv(root + os.path.join('\data', 'processed', 'trainO3.csv'), index=True)
    # evalO3.to_csv(root + os.path.join('\data', 'processed', 'evalO3.csv'), index=True)
    # testO3.to_csv(root + os.path.join('\data', 'processed', 'testO3.csv'), index=True)
    print('Data Preprocessed and Saved')
