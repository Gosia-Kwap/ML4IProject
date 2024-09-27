
from datetime import timedelta, datetime
import io
import dateutil 
import requests
import time
import pandas as pd
import os
import sys

cwd = os.getcwd()
sys.path.append(os.path.dirname(cwd)+ "/config/")
from config.logs import Logs


class Load():
    def __init__(self):
        self._logs = Logs()
        pass
        
    def data_to_csv(self, data, type, name: str = 'data'):
        if type == "raw":
            file_path = (os.getcwd() + f"/data/raw/{name}.csv")

        elif type == "processed":
             file_path = (os.getcwd() + f"/data/processed/{name}.csv")
   
        data.to_csv(file_path, index=False)

    def _get_station_info(self, station_id: str, start_time: str, end_time: str, max_retries: int =10):
        gateway_url = "https://api.luchtmeetnet.nl"
        url = f"{gateway_url}/open_api/measurements?station_number={station_id}&formula=&page=&order_by=timestamp_measured&order_direction=desc&end={end_time}&start={start_time}"

        payload = {}
        headers = {}

        retries = 0
        delay = 300  # initial delay in seconds

        while retries < max_retries:
            try:
                # Get data from url with timeout
                response = requests.get(url, headers=headers, data=payload, timeout=10)

                # Check if the response was successful
                response.raise_for_status()

                # Parse the response JSON
                try:
                    data = response.json()['data']
                except (ValueError, KeyError) as e:
                    raise ValueError(f"Invalid JSON response or missing 'data' field for station {station_id}: {e}")
                info_str = f"Data successfully retrieved for station {station_id}"
                self._logs.load_logs(info_str = info_str)

                return data

            except requests.exceptions.Timeout:
                raise TimeoutError(f"Request to station {station_id} timed out.")
            
            except requests.exceptions.ConnectionError:
                raise ConnectionError(f"Network problem while trying to retrieve data for station {station_id}.")

            except requests.exceptions.HTTPError as http_err:
                if response.status_code == 429:
                    retries += 1
                    retry_after = response.headers.get("Retry-After")
                    if retry_after:
                        delay = int(retry_after)
                    else:
                        delay += 10  # Linear backoff

                    debug_str = f"HTTP 429 error: Too many requests. Retrying in {delay} seconds... (Attempt {retries}/{max_retries})"    
                    self._logs.load_logs(debug_str = debug_str)
                    
                    time.sleep(delay)
                else:
                    raise requests.exceptions.HTTPError(f"HTTP error occurred for station {station_id}: {http_err}")

            except requests.exceptions.RequestException as req_err:
                raise requests.exceptions.RequestException(f"Error occurred while requesting data for station {station_id}: {req_err}")

        raise requests.exceptions.RequestException(f"Failed to retrieve data for station {station_id} after {max_retries} attempts.")


    def get_pollution_data(self, station_id: str, start_time: str, end_time: str):
        all_data = []
        current_start = dateutil.parser.parse(start_time)
        end_time = dateutil.parser.parse(end_time)
        while current_start < end_time:
            next_end = min(current_start + timedelta(days=7), end_time)
            data = self._get_station_info(station_id, current_start.isoformat(), next_end.isoformat())
            
            info_str = f"Data successfully retrieved for \
station {station_id} for period {current_start.isoformat()} to {next_end.isoformat()}"    
            self._logs.load_logs(info_str = info_str)
            
            
            all_data.extend(data)
            current_start = next_end + timedelta(days=1)
        return pd.json_normalize(all_data)
 
    def _is_numeric_line(self,line: str):
            parts = line.split(',')
            return all(part.strip().replace('.', '', 1).isdigit() for part in parts if part.strip())

    def _txt_to_df(self,txt_file: str):
        start_idx = None
        lines = txt_file.splitlines()

        for i, line in enumerate(lines):
            if self._is_numeric_line(line):
                start_idx = i - 1
                break
        df = pd.read_csv(io.StringIO("\n".join(lines[start_idx:])), sep=',')

        return df

    def get_weather_data(self, station_id: int, start_date: str, end_date: str):

        url = "https://www.daggegevens.knmi.nl/klimatologie/daggegevens"

        # start_date_str = start_date.strftime('%Y%m%d')
        start_date_str = datetime.fromisoformat(start_date).strftime('%Y-%m-%d')
        end_date_str =  datetime.fromisoformat(end_date).strftime('%Y-%m-%d')
        
        params = {
            'start': start_date_str,      
            'end': end_date_str,          
            'vars': 'ALL',          
            'stns': station_id,           
            'fmt': 'csv',                 
        }

        response = requests.post(url, data=params)

        if response.status_code == 200:
            info_str = f"Data successfully retrieved for station {station_id} from {start_date_str} to {end_date_str}"       
            self._logs.load_logs(info_str = info_str)
            df = self._txt_to_df(response.text)
            return df
        else:
            raise KeyError(f"Failed to retrieve data: {response.status_code}")

    def merge_data(self, pollution_data: pd.DataFrame, weather_data: pd. DataFrame):
        df_pollution = pollution_data.groupby('timestamp_measured').mean(numeric_only=True).reset_index()
        df_pollution['timestamp_measured'] = pd.to_datetime(df_pollution['timestamp_measured'])

        pollution_daily_mean = df_pollution.groupby(pd.Grouper(key='timestamp_measured', freq='D')).mean().reset_index()

        pollution_daily_mean['date'] = pd.to_datetime(pollution_daily_mean['timestamp_measured']).dt.date
        
        weather_data['date'] = pd.to_datetime(weather_data['YYYYMMDD'], format='%Y%m%d').dt.date
    
        merged_df = pd.merge(pollution_daily_mean, weather_data, on='date', how='inner')
        return merged_df   

    def loading_pipeline(self, weth_station_id,station_ids, start_time, end_time):
        weather_data = self.get_weather_data(weth_station_id, start_time, end_time)
        data = pd.DataFrame()
    
        for station_id in station_ids:
            data_station = self.get_pollution_data(station_id, start_time, end_time)
            data = pd.concat([data_station, data], ignore_index = True)

        return weather_data, data
    