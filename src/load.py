
from datetime import timedelta
import dateutil 
import requests
import time
import pandas as pd
import os
class Load():
        
    def data_to_csv(self, data, type):
        if type == "raw":
            file_path = (os.getcwd() + "/data/raw/raw_data.csv")

        elif type == "processed":
             file_path = (os.getcwd() + "/data/processed/processed_data.csv")
   
        data.to_csv(file_path, index=False)

    def _get_station_info(self, station_id, start_time, end_time, max_retries=20):
        gateway_url = "https://api.luchtmeetnet.nl"
        url = f"{gateway_url}/open_api/measurements?station_number={station_id}&formula=&page=&order_by=timestamp_measured&order_direction=desc&end={end_time}&start={start_time}"

        payload = {}
        headers = {}

        retries = 0
        delay = 5  # initial delay in seconds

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

                print(f"Data successfully retrieved for station {station_id}")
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
                        delay *= 2  # Exponential backoff

                    print(f"HTTP 429 error: Too many requests. Retrying in {delay} seconds... (Attempt {retries}/{max_retries})")
                    time.sleep(delay)
                else:
                    raise requests.exceptions.HTTPError(f"HTTP error occurred for station {station_id}: {http_err}")

            except requests.exceptions.RequestException as req_err:
                raise requests.exceptions.RequestException(f"Error occurred while requesting data for station {station_id}: {req_err}")

        raise requests.exceptions.RequestException(f"Failed to retrieve data for station {station_id} after {max_retries} attempts.")


    def get_data(self, station_id, start_time, end_time):
        all_data = []
        current_start = dateutil.parser.parse(start_time)
        end_time = dateutil.parser.parse(end_time)
        while current_start < end_time:
            next_end = min(current_start + timedelta(days=7), end_time)
            data = self._get_station_info(station_id, current_start.isoformat(), next_end.isoformat())
            print(f"Data successfully retrieved for station {station_id} for period {current_start.isoformat()} to {next_end.isoformat()}")
            all_data.extend(data)
            current_start = next_end + timedelta(days=1)
        return pd.json_normalize(all_data)
    
