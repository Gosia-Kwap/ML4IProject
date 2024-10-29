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


def preprocess_data(data, pollutant):
    
    pca_path=os.path.join(os.getcwd(), 'models', 'pca_model')
    scaler_path=os.path.join(os.getcwd(), 'models', 'scaler')
    processing  = ProcessingDeployment(pollutant,pca_model_file=pca_path, scaler_file=scaler_path)
    processed, is_out_minmax = processing.feature_engineering_pipeline(data.iloc[-7:], train = False)
    is_outlier = processing.outliers_with_extreme_event_detection(data)
    
    return processed.iloc[[-1]], is_outlier, is_out_minmax>0


def load_model(pollutant):
    
    model_path = os.path.join(os.getcwd(), 'models', f'random_forest_{pollutant}.pkl')
    if os.path.exists(model_path):
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
            return model
    else:
        raise FileNotFoundError(f"model file '{model_path}' not found")
    
    
def revert_normalisation(data, pollutant):
    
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


def generate_predictions(yesterday, pollutant):
    
    path = os.path.join(os.getcwd(),'app','data', f'predictions_{pollutant}.csv')
    dates = pd.date_range(start=dt.date.today(), periods=3, freq='D')
    rf_model = load_model(pollutant)
    new_predictions = rf_model.predict(yesterday)
    today_str = dt.date.today().strftime('%Y-%m-%d')
    predicted_df = pd.DataFrame({'predicted_on': today_str,'date': dates, f'{pollutant}': new_predictions[0]})
    predicted_df = revert_normalisation(predicted_df, pollutant)
    predicted_df.to_csv(path, mode='a', index=False, header=False)
    
    return pd.read_csv(path)


def outlier_file(is_outlier, pollutant, is_out_minmax):
    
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

def load_metric(pollutant):
    root = os.getcwd()
    scaler_path=os.path.join(root, 'models', 'scaler')
    metric = GenerateMetrics(scaler_path, root, pollutant)
    metric.generate_metric('NO2')

def updating_files(pollutant):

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
