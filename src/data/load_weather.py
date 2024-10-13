
from datetime import datetime
import io
import requests
import pandas as pd
from .load_abc import LoadABC


class LoadWeather(LoadABC):
    
     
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

    def get_data(self, station_id: int, start_date: str, end_date: str):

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
