import os
import pickle
from sklearn.base import BaseEstimator



class ModelSaverLoader:
    def __init__(self, model_name: str, pollutant:str, model: BaseEstimator=None):
        self.model = model
        self.model_name = model_name
        self.pollutant = pollutant
        self.file_path = None

    @staticmethod
    def ensure_dir_exists(file_path):
        """Ensures the directory exists for the given file path."""
        dir_name = os.path.dirname(file_path)
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)

    def save_model(self, model: BaseEstimator, model_name: str, pollutant: str, file_path: str = None) -> None:
        """
        Saves a given machine learning model to a specified file location.

        This method saves a scikit-learn model (or any compatible machine learning model) 
        to a `.pkl` file. The file name is generated based on the provided model name 
        and pollutant type. If a file path is not specified, a default path is constructed.

        Args:
            model (BaseEstimator): The machine learning model to be saved (e.g., RandomForestRegressor).
            model_name (str): The base name to use for the saved model file.
            pollutant (str): The pollutant associated with the model, used to differentiate models.
                            It is appended to the file name to distinguish between different pollutants.
            file_path (str, optional): The full path where the model file will be saved. 
                                    If not provided, a default path will be generated.
        """
        if file_path is None:
            root = os.path.dirname(os.path.dirname(os.getcwd()))
            file_path = f'{root}/ML4IProject/src/models/{model_name}_{pollutant}.pkl'
            self.file_path = file_path
        self.ensure_dir_exists(file_path)
        
        with open(file_path, 'wb') as file:
            pickle.dump(model, file)


    def load_model(self, file_path: str = None) -> BaseEstimator: 
        """
        Loads a scikit-learn model from a specified file location.

        This method loads a previously saved scikit-learn model from a `.pkl` file.
        The file path is either provided as an argument or defaults to an internal path.

        Args:
            file_path (str, optional): The full path to the model file. If not provided,
                                    the method will use the internal `self.file_path`.

        Returns:
            BaseEstimator: The loaded scikit-learn model (e.g., RandomForestRegressor).

        Raises:
            FileNotFoundError: If the specified file path does not exist.
            IOError: If there is an issue reading the file.

        """
        if file_path is None:
            file_path = self.file_path
            if self.file_path is None:
                raise FileNotFoundError('No file path provided.')
        with open(file_path, 'rb') as file:
            loaded_model = pickle.load(file)
        return loaded_model
