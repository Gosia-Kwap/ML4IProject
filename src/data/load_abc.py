from abc import ABC, abstractmethod
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from config.logs import Logs

class LoadABC(ABC):
    def __init__(self):
        self._logs = Logs()

    def data_to_csv(self, data, type, name: str = 'data'):
        if type == "raw":
            root = os.path.dirname(os.path.dirname(os.getcwd()))
            file_path = (root + f"/data/raw/{name}.csv")

        elif type == "processed":
             file_path = (root + f"/data/processed/{name}.csv")
   
        data.to_csv(file_path, index=False)
    
    @abstractmethod
    def get_data(self, station_id: int, start_date: str, end_date: str):
        pass

