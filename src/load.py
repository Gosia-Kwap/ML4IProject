
from datetime import timedelta
import dateutil 
import requests
import pandas as pd
import os
class Load():
        
    def data_to_csv(self, data, type):
        if type == "raw":
            file_path = (os.getcwd() + "/data/raw/raw_data.csv")

        elif type == "processed":
             file_path = (os.getcwd() + "/data/processed/processed_data.csv")
   
        data.to_csv(file_path, index=False)

    def _get_station_info(self, station_id, start_time, end_time):

        #this gets all the data of today -3hours :)
        gateway_url = "https://api.luchtmeetnet.nl"

        url = f"{gateway_url}/open_api/measurements?station_number={station_id}&formula=&page=&order_by=timestamp_measured&order_direction=desc&end={end_time}&start={start_time}"

        payload={}
        headers = {}

        # Get data from url
        response = requests.request("GET", url, headers=headers, data=payload)

        # Data collected succesfully
        if response.status_code == 200:
            data = response.json()['data']
            
            print(f"Data successfully retrieved for station {station_id}")
            return data
        else:
            raise TypeError(f"Failed to retrieve data for station ID {station_id}")

    def get_data(self, station_id, start_time, end_time):
        all_data = []
        current_start = dateutil.parser.parse(start_time)
        end_time = dateutil.parser.parse(end_time)
        while current_start < end_time:
            next_end = min(current_start + timedelta(days=7), end_time)
            data = self._get_station_info(station_id, current_start.isoformat(), next_end.isoformat())
            all_data.extend(data)
            current_start = next_end + timedelta(days=1)
        return pd.json_normalize(all_data)
    
