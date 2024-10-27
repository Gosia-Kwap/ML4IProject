
from datetime import datetime
import io
import requests
import pandas as pd
from .load_abc import LoadABC


class LoadWeather(LoadABC):
    
     
    def _is_numeric_line(self,line: str) -> bool:
        """Check if a line is numeric.

        Args:
            line (str): The line to check.

        Returns:
            bool: True if the line is numeric, False otherwise.
        """
        parts = line.split(',')
        for part in parts:
            stripped_part = part.strip()
            if stripped_part.startswith('-'): 
                part_is_digit=stripped_part[1:].replace('.', '', 1).isdigit()
            else:
                part_is_digit = part.strip().replace('.', '', 1).isdigit()
            
            if not part_is_digit:
                continue
            return True
            


    def _txt_to_df(self,txt_file: str) -> pd.DataFrame:
        """
        Convert a  .txt file to a pandas DataFrame.

        Args:
            txt_file (str): The contents of the .txt file as a string.

        Returns:
            pd.DataFrame: The DataFrame of the numeric data.
        """
        start_idx = None
        lines = txt_file.splitlines()
        print(self._is_numeric_line(lines[-1]))
        print("isfbisfhis")
        for i, line in enumerate(lines):
            if self._is_numeric_line(line):
                start_idx = i - 1
                break
        df = pd.read_csv(io.StringIO("\n".join(lines[start_idx:])), sep=',')

        return df

    def get_data(self, station_id: int, start_date: str, end_date: str) -> pd.DataFrame:

        """
        Retrieves data from the KNMI website for a given station and time period.

        Args:
            station_id (int): The id of the station to retrieve data from.
            start_date (str): The start date of the data to retrieve (inclusive).
            end_date (str): The end date of the data to retrieve (inclusive).

        Returns:
            pd.DataFrame: The DataFrame containing the retrieved data.

        Raises:
            KeyError: If the request fails.
        """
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
