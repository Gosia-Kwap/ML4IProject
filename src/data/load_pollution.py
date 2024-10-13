from datetime import timedelta
import dateutil 
import requests
import time
import pandas as pd
from .load_abc import LoadABC


class LoadPollution(LoadABC):

    def _get_station_info(self, station_id: str, start_time: str, end_time: str, max_retries: int =10) -> list:
        """
        Retrieves measurements from a given station in the given time period.

        Args:
            station_id (str): The ID of the station to retrieve the measurements from.
            start_time (str): The start time of the period to retrieve the measurements from.
            end_time (str): The end time of the period to retrieve the measurements from.
            max_retries (int, optional): The maximum number of retries to perform if the request fails. Defaults to 10.

        Returns:
            list: The measurements retrieved from the station in the given time period.

        Raises:
            TimeoutError: If the request times out after max_retries attempts.
            ConnectionError: If a network problem occurs while trying to retrieve the data after max_retries attempts.
            HTTPError: If an HTTP error occurs while trying to retrieve the data after max_retries attempts.
            RequestException: If any other request exception occurs while trying to retrieve the data after max_retries attempts.
        """
        gateway_url = "https://api.luchtmeetnet.nl"
        url = f"{gateway_url}/open_api/measurements?station_number={station_id}&formula=&page=&order_by=timestamp_measured&order_direction=desc&end={end_time}&start={start_time}"

        payload = {}
        headers = {}

        retries = 0
        delay = 3  # initial delay in seconds

        while retries < max_retries:
            try:
                # Get data from url with timeout
                response = requests.get(url, headers=headers, data=payload)

                # Check if the response was successful
                response.raise_for_status()
                # Wait for three seconds so that it does not request more than the set limit (1 request/3sec)
                time.sleep(delay)

                # Parse the response JSON
                try:
                    data = response.json()['data']
                except (ValueError, KeyError) as e:
                    raise ValueError(f"Invalid JSON response or missing 'data' field for station {station_id}: {e}")
                return data

            except requests.exceptions.Timeout:
                raise TimeoutError(f"Request to station {station_id} timed out.")
            
            except requests.exceptions.ConnectionError:
                raise ConnectionError(f"Network problem while trying to retrieve data for station {station_id}.")

            except requests.exceptions.HTTPError as http_err:


                    raise requests.exceptions.HTTPError(f"HTTP error occurred for station {station_id}: {http_err}")

            except requests.exceptions.RequestException as req_err:
                raise requests.exceptions.RequestException(f"Error occurred while requesting data for station {station_id}: {req_err}")

        raise requests.exceptions.RequestException(f"Failed to retrieve data for station {station_id} after {max_retries} attempts.")


    def get_data(self, station_id: str, start_time: str, end_time: str) -> pd.DataFrame:
        """
        Retrieves all data from a given station for a given time period.

        This function does so by making multiple requests for 7 day periods, 
        as the API does not allow for larger time ranges.

        Parameters
        ----------
        station_id : str
            The id of the station to retrieve data from.
        start_time : str
            The start time of the data to retrieve (inclusive).
        end_time : str
            The end time of the data to retrieve (inclusive).

        Returns
        -------
        pd.DataFrame
            A DataFrame containing all the data from the given station for the given time period.
        """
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
