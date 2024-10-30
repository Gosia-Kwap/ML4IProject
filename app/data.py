from datetime import datetime
import pandas as pd
import numpy as np
import os

# WHO guidelines for NO2 --> i am not sure what scale our data is in
pollutants = ['NO2', 'O3']
who_limits = {'NO2': 25, 'O3': 100} 

#filter data based selections
def filter_data(selected_date, days_back, pollutant):
    df = pd.read_csv(os.path.join(os.getcwd(),'data', 'merged.csv'))
    df['date'] = pd.to_datetime(df['date'])
    end_date = pd.to_datetime(selected_date)
    start_date = end_date - pd.Timedelta(days=days_back)
    filtered_df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
    if not filtered_df.empty:
        return filtered_df[['date', pollutant]]
    else:
        return pd.DataFrame()
    
# Generates the WHO guideline data
def who_data(selected_date, days_back = 3, pollutant = 'NO2', next = False):
    if not next:
        who_df = pd.DataFrame(index=range(days_back +1), columns=['date', f'{pollutant}'])
        end_date = pd.to_datetime(selected_date)
        start_date = end_date - pd.Timedelta(days=days_back)
        who_df['date'] = pd.date_range(start=start_date, periods=days_back+1)
    else:
        who_df = pd.DataFrame(index=range(days_back), columns=['date', f'{pollutant}'])
        start_date = pd.to_datetime(selected_date)
        who_df['date'] = pd.date_range(start=start_date, periods=days_back)

    who_df[pollutant]=who_limits[pollutant]
    return who_df

def first_date(pollutant):
    # Get the first date
    df = pd.read_csv(f'data/predictions_{pollutant}.csv')
    return df.iloc[2::3].tail(20)