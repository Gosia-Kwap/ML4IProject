import pandas as pd
import datetime as dt
import pickle
import numpy as np
import os
import panel as pn
from sklearn import metrics
import plotly.graph_objs as go
import sys
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from processing_deployment import ProcessingDeployment
sys.path.append(os.getcwd())
from src.data.loading_pipeline import loading_pipeline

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

    path=os.path.join(os.getcwd(),'app','data','merged.csv')
    df = pd.read_csv(path)
    df['date'] = pd.to_datetime(df['date'])

    
    if not(df['date'].dt.date.iloc[-1] == yesterday.date()):
       
        end_time = yesterday.isoformat(timespec='seconds')
        start_time = df['date'].iloc[-1] + dt.timedelta(days=1)
        start_time = start_time.isoformat(timespec='seconds')
    
        data = loading_pipeline(weth_station_id, station_ids, start_time, end_time, save = False, returnining=True)
        
        # append to raw csv
        benz_idx = df.columns.get_loc('benzeen')
        data.insert(benz_idx, 'benzeen', np.nan)
        data.to_csv(path, mode='a', index= False, header=False)
        
    return pd.read_csv(path)

if __name__ =="__main__":
    fetch_data()