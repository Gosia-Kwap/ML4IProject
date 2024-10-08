import pandas as pd
from load_weather import LoadWeather
from load_pollution import LoadPollution


def clean_data(data: pd.DataFrame): 
        clean_data = data.pivot_table(
                index = ['timestamp_measured', 'station_number'], 
                columns = 'formula', 
                values = 'value').reset_index()

        return clean_data

def compress_data(pollution_data: pd.DataFrame) -> pd.DataFrame:
        df_pollution = pollution_data.groupby('timestamp_measured').mean(numeric_only=True).reset_index()
        df_pollution['timestamp_measured'] = pd.to_datetime(df_pollution['timestamp_measured'])
        pollution_daily_mean = df_pollution.groupby(pd.Grouper(key='timestamp_measured', freq='D')).mean().reset_index()

        return pollution_daily_mean

def merge_data(pollution_daily_mean: pd.DataFrame, weather_data: pd. DataFrame):
        pollution_daily_mean['date'] = pd.to_datetime(pollution_daily_mean['timestamp_measured']).dt.date
        
        weather_data['date'] = pd.to_datetime(weather_data['YYYYMMDD'], format='%Y%m%d').dt.date
    
        merged_df = pd.merge(pollution_daily_mean, weather_data, on='date', how='inner')
        return merged_df   

def loading_pipeline(weth_station_id, pollutants_station_ids, start_time, end_time):
        load_weather = LoadWeather()
        load_pollution = LoadPollution()

        weather_data = load_weather.get_data(weth_station_id, start_time, end_time)
        pollution_data = pd.DataFrame()

        for station_id in station_ids:
            data_station = load_pollution.get_data(station_id, start_time, end_time)
            data_station = clean_data(data_station)
            data_station = compress_data(data_station)

            load_pollution.data_to_csv(data_station, "raw", f"pollution{station_id}")
            pollution_data = pd.concat([data_station, pollution_data], ignore_index = True)

        merged = merge_data(pollution_data, weather_data)

        # Data in csv
        load_weather.data_to_csv(weather_data, "raw", "weather")
        load_pollution.data_to_csv(pollution_data, "raw", "pollution_total")
        load_pollution.data_to_csv(merged, "raw", "merge")

if __name__ == "__main__":
    
        weth_station_id = "260" # De Bilt Utrecht station
        station_ids = ['NL10636']#, 'NL10639', 'NL10643']
        start_time = '2013-12-30T09:00:00'
        end_time = '2014-01-02T09:00:00'

        loading_pipeline(weth_station_id, station_ids, start_time, end_time)