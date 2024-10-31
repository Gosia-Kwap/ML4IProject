import pandas as pd
import datetime as dt
import pickle
import numpy as np
import os
import sys
from uploading_metric import GenerateMetrics
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from processing_deployment import ProcessingDeployment
sys.path.append(os.getcwd())
from src.data.loading_pipeline import loading_pipeline

path_merge = os.path.join(os.getcwd(),'app','data','merged.csv')
df = pd.read_csv(path_merge)
df['date'] = pd.to_datetime(df['date'])

pollutants = ['NO2', 'O3']

 
def fetch_data(): 
    
    """
    This function fetches data from the APIs and updates the merged csv file.
    
    Parameters:
    None
    
    Returns:
    pd.DataFrame: The updated merged DataFrame
    """
    weth_station_id = "260"
    station_ids = ['NL10636', 'NL10639', 'NL10643']
    
    yesterday = dt.datetime.today() - dt.timedelta(days=2)
    yesterday = yesterday.replace(hour=23, minute=0, second=0)
    df = pd.read_csv(path_merge)
    df['date'] = pd.to_datetime(df['date'])
    
    if not(df['date'].dt.date.iloc[-1] == yesterday.date()):
       
        end_time = yesterday.isoformat(timespec='seconds')
        start_time = df['date'].iloc[-1] + dt.timedelta(days=1)
        start_time = start_time.isoformat(timespec='seconds')

        data = loading_pipeline(weth_station_id, station_ids, start_time, end_time, save = False, returnining=True)
        
        # append to raw csv
        benz_idx = df.columns.get_loc('benzeen')
        data.insert(benz_idx, 'benzeen', np.nan)
        data.to_csv(path_merge, mode='a', index= False, header=False)
        

    return pd.read_csv(path_merge)


def preprocess_data(data: pd.DataFrame, pollutant: str = 'NO2'):
    
    """
    Preprocesses the last 7 days of data for prediction.
    
    Parameters:
    data (pd.DataFrame): The DataFrame of data to preprocess
    pollutant (str): The name of the pollutant to preprocess
    
    Returns:
    tuple: A tuple of (pd.DataFrame, bool, bool)
        The first element is the last day of the preprocessed data
        The second element is a boolean indicating if the data is an outlier
        The third element is a boolean indicating if the data is outside the min-max range
    """
    pca_path=os.path.join(os.getcwd(), 'models', 'pca_model')
    scaler_path=os.path.join(os.getcwd(), 'models', 'scaler')
    processing  = ProcessingDeployment(pollutant,pca_model_file=pca_path, scaler_file=scaler_path)
    processed, is_out_minmax = processing.feature_engineering_pipeline(data.iloc[-7:], train = False)
    is_outlier = processing.outliers_with_extreme_event_detection(data)
    
    return processed.iloc[[-1]], is_outlier, is_out_minmax>0


def load_model(pollutant: str = 'NO2'):
    
    """
    Loads a saved model from a pickle file.
    
    Parameters:
    pollutant (str): The name of the pollutant to load the model for. Defaults to 'NO2'.
    
    Returns:
    model: The loaded model.
    
    Raises:
    FileNotFoundError: If the model file does not exist.
    """
    model_path = os.path.join(os.getcwd(), 'models', f'random_forest_{pollutant}.pkl')
    if os.path.exists(model_path):
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
            return model
    else:
        raise FileNotFoundError(f"model file '{model_path}' not found")
    
    
def revert_normalisation(data: pd.DataFrame, pollutant: str = 'NO2'):
    
    """
    Revert normalisation of the given pollutant in the given DataFrame.
    
    Parameters:
    data (pd.DataFrame): The DataFrame containing the normalised pollutant values
    pollutant (str): The name of the pollutant to revert normalisation for. Defaults to 'NO2'.
    
    Returns:
    pd.DataFrame: The DataFrame with the pollutant values reverted to their original scale
    """
    
    scaler_path = os.path.join(os.getcwd(), 'models', f'scaler_{pollutant}.pkl') ## to change in normal file
    if pollutant == 'NO2':
        scaler = pickle.load(open(scaler_path, 'rb'))
        idx = 0
    elif pollutant == 'O3':
        scaler = pickle.load(open(scaler_path, 'rb'))
        idx = 2
    feature_min = scaler.data_min_[idx]
    feature_max = scaler.data_max_[idx]
    data[pollutant] = data[pollutant] * (feature_max-feature_min) + feature_min
    
    return data


def generate_predictions(yesterday: pd.DataFrame, pollutant: str = 'NO2' ):
    
    """
    Generate predictions for the next 3 days based on the input DataFrame.
    
    Parameters:
    yesterday (pd.DataFrame): The DataFrame of the previous 7 days of data, with the last row being the most recent data point.
    pollutant (str): The name of the pollutant to make predictions for. Defaults to 'NO2'.
    
    Returns:
    pd.DataFrame: The DataFrame containing the predictions for the next 3 days, with the date column being the date of the prediction and the pollutant column being the predicted value.
    
    """
    path = os.path.join(os.getcwd(),'app','data', f'predictions_{pollutant}.csv')
    dates = pd.date_range(start=dt.date.today(), periods=3, freq='D')
    rf_model = load_model(pollutant)
    new_predictions = rf_model.predict(yesterday)
    today_str = dt.date.today().strftime('%Y-%m-%d')
    predicted_df = pd.DataFrame({'predicted_on': today_str,'date': dates, f'{pollutant}': new_predictions[0]})
    predicted_df = revert_normalisation(predicted_df, pollutant)
    predicted_df.to_csv(path, mode='a', index=False, header=False)
    
    return pd.read_csv(path)


def outlier_file(is_outlier: bool, pollutant: str = 'NO2', is_out_minmax: bool = False):
    
    """
    Saves the outlier information to a csv file.
    
    Parameters:
    is_outlier (bool): Whether the data point is an outlier or not
    pollutant (str): The name of the pollutant the outlier is for. Defaults to 'NO2'.
    is_out_minmax (bool): Whether the data point is outside the min-max range
    
    Returns:
    None
    """
    
    today = dt.datetime.today().date()
    new_row = pd.DataFrame({'date': [today], f'is_outlier_{pollutant}': [is_outlier], f'is_out_minmax_{pollutant}':is_out_minmax })
    path = os.path.join(os.getcwd(), 'app','data',f'outliers_{pollutant}.csv')
    file = pd.read_csv(path)
    file['date']=pd.to_datetime(file['date'])
    if not(file['date'].iloc[-1].date() == today):
        print('different days')
        if not os.path.exists(path):
            new_row.to_csv(path, index=False)
        else:
            new_row.to_csv(path, mode='a', index=False, header=False)

def load_metric(pollutant: str = 'NO2'):
    """
    Loads the metrics for a given pollutant.
    
    Parameters:
    pollutant (str): The name of the pollutant to load the metrics for.
    
    Returns:
    None
    """
    root = os.getcwd()
    scaler_path=os.path.join(root, 'models', 'scaler')
    metric = GenerateMetrics(scaler_path, root, pollutant)
    metric.generate_metric(pollutant)

def updating_files(pollutant: 'NO2'):

    """
    Updates prediction files and metrics for a given pollutant.

    Parameters:
    pollutant (str): The name of the pollutant to update predictions and metrics for.

    None
    """
    prediction_path = os.path.join(os.getcwd(), 'app','data',f'predictions_{pollutant}.csv') 
    predictions = pd.read_csv(prediction_path)
    predictions['date'] = pd.to_datetime(predictions['date'])
    tomorrow = dt.datetime.today().date()

    # if prediction is not up to date
    if not (predictions['date'].dt.date.iloc[-3]==tomorrow):
        all_data = fetch_data()
        yesterday, is_outlier, is_out_minmax = preprocess_data(all_data, pollutant)
        outlier_file(is_outlier, pollutant, is_out_minmax)
        predictions = generate_predictions(yesterday, pollutant)
        metrics = load_metric(pollutant)
        


def main():
    for pollutant in pollutants:
        updating_files(pollutant)

if __name__=="__main__":
    main()
