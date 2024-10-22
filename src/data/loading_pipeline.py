import pandas as pd
from .load_weather import LoadWeather
from .load_pollution import LoadPollution


def clean_data(data: pd.DataFrame) -> pd.DataFrame: 
        """
        This function takes a pandas DataFrame of pollution data and converts it into a clean.

        Args:
        - data (pd.DataFrame): A pandas DataFrame containing the pollution data.

        Returns:
        - clean_data (pd.DataFrame): A clean, station-based DataFrame of the pollution data.
        """
        clean_data = data.pivot_table(
                index = ['timestamp_measured', 'station_number'], 
                columns = 'formula', 
                values = 'value').reset_index()

        return clean_data

def compress_data(pollution_data: pd.DataFrame) -> pd.DataFrame:
        """
        This function takes a pandas DataFrame of pollution data and compresses it into a DataFrame of daily means.

        Args:
        - pollution_data (pd.DataFrame): A pandas DataFrame containing the pollution data.

        Returns:
        - pollution_daily_mean (pd.DataFrame): A pandas DataFrame of daily means of the pollution data.
        """
        df_pollution = pollution_data.groupby('timestamp_measured').mean(numeric_only=True).reset_index()
        df_pollution['timestamp_measured'] = pd.to_datetime(df_pollution['timestamp_measured'])
        pollution_daily_mean = df_pollution.groupby(pd.Grouper(key='timestamp_measured', freq='D')).mean().reset_index()

        return pollution_daily_mean

def merge_data(pollution_daily_mean: pd.DataFrame, weather_data: pd. DataFrame) -> pd.DataFrame:
        """
        This function takes two pandas DataFrames, one of daily means of pollution data and one of weather data,
        and merges them on the date.

        Args:
        - pollution_daily_mean (pd.DataFrame): A pandas DataFrame of daily means of pollution data.
        - weather_data (pd.DataFrame): A pandas DataFrame of weather data.

        Returns:
        - merged_df (pd.DataFrame): A pandas DataFrame of the merged data.
        """
        pollution_daily_mean['date'] = pd.to_datetime(pollution_daily_mean['timestamp_measured']).dt.date
        
        weather_data['date'] = pd.to_datetime(weather_data['YYYYMMDD'], format='%Y%m%d').dt.date
    
        merged_df = pd.merge(pollution_daily_mean, weather_data, on='date', how='inner')
        return merged_df   

def loading_pipeline(weth_station_id, station_ids, start_time, end_time, save:bool = True, returnining:bool = False) -> pd.DataFrame:
        """
        This function takes a weather station id and a list of pollution station ids, and loads the corresponding data from the respective APIs.
        It then cleans the data, compresses the pollution data into a DataFrame of daily means, and merges the two DataFrames on the date.
        If save is True, the data is saved as three .csv files: one for the weather data, one for the pollution data, and one for the merged data.

        Args:
        - weth_station_id (int): The id of the weather station to retrieve data from.
        - station_ids (list): A list of the ids of the pollution stations to retrieve data from.
        - start_time (str): The start date of the data to retrieve (inclusive) in the format '%Y-%m-%d'.
        - end_time (str): The end date of the data to retrieve (inclusive) in the format '%Y-%m-%d'.
        - save (bool): If True, the data will be saved as .csv files. Defaults to True.

        Returns:
        - merged (pd.DataFrame): The merged DataFrame of the pollution and weather data.
        """
        load_weather = LoadWeather()
        load_pollution = LoadPollution()

        weather_data = load_weather.get_data(weth_station_id, start_time, end_time)
        pollution_data = pd.DataFrame()

        for station_id in station_ids:
            data_station = load_pollution.get_data(station_id, start_time, end_time)
            pollution_data = pd.concat([data_station, pollution_data], ignore_index = True)
        
        pollution_data = clean_data(pollution_data)
        pollution_data = compress_data(pollution_data)
        merged = merge_data(pollution_data, weather_data)

        # Data in csv
        if save:
                load_weather.data_to_csv(weather_data, "raw", "weather")
                load_pollution.data_to_csv(pollution_data, "raw", "pollution_total")
                load_pollution.data_to_csv(merged, "raw", "merge")
        if returnining:
               return merged


if __name__ == "__main__":
    
        weth_station_id = "260" # De Bilt Utrecht station
        station_ids = ['NL10636', 'NL10639', 'NL10643']
        start_time = '2013-12-30T09:00:00'
        end_time = '2014-01-02T09:00:00'

        loading_pipeline(weth_station_id, station_ids, start_time, end_time)
