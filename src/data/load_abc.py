from abc import ABC, abstractmethod
import os
import sys
import pandas as pd
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from config.logs import Logs

class LoadABC(ABC):
    def __init__(self) -> None:
        """
        Constructor of the Logs class.

        This method is used to initialize the Logs class.  It creates an
        instance of the Logs class.

        Parameters
        ----------
        None

        Returns
        -------
        None
        """
        self._logs = Logs()

    def data_to_csv(self, data: pd.DataFrame, type: str, name: str = 'data') -> None:
        
        """
        Saves the given data to a csv file in either the raw or processed data directories.

        Parameters
        ----------
        data : pd.DataFrame
            The data to be saved to a csv file.
        type : str
            The type of data, either 'raw' or 'processed'.
        name : str
            The name of the csv file. The default is 'data'.

        Returns
        -------
        None
        """
        root = os.path.dirname(os.path.dirname(os.getcwd()))
        if type == "raw":
            file_path = (root + f"/data/raw/{name}.csv")

        elif type == "processed":
            file_path = (root + f"/data/processed/{name}.csv")
   
        data.to_csv(file_path, index=False)
    
    @abstractmethod
    def get_data(self, station_id: int, start_date: str, end_date: str) -> None: 
        """
        Abstract method to get data from a given data source.
        
        Parameters
        ----------
        station_id : int
            The id of the station to retrieve data from.
        start_date : str
            The start date of the data to retrieve (inclusive).
        end_date : str
            The end date of the data to retrieve (inclusive).
        
        Returns
        -------
        None
        """
        pass

