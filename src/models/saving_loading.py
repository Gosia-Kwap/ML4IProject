import os
import pickle
from sklearn.base import BaseEstimator



class ModelSaverLoader:
    def __init__(self, model: BaseEstimator=None, model_name: str=None, pollutant: str="NO2"):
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

    def save_model(self, model: BaseEstimator, model_name: str, pollutant: str="NO2", file_path:str=None) -> None:
        """
        Saves a given machine learning model to a specified file location.

        This function saves a scikit-learn model (or any compatible model) to a 
        `.pkl` file. The file is named based on the provided model name and pollutant.
        The saved model can be loaded later for predictions or further training.

        Args:
            model: The machine learning model to be saved (e.g., RandomForestRegressor).
            model_name (str): The name to use when saving the model file.
            pollutant (str, optional): The pollutant associated with the model, used to 
                                    differentiate models. Defaults to "NO2".
        
        Returns:
            None
        """
        if file_path is None:
            root = os.path.dirname(os.path.dirname(os.getcwd()))
            file_path = (root + f'/ML4IProject/src/models/{model_name}_{pollutant}.pkl')
            self.file_path = file_path
        self.ensure_dir_exists(file_path)
        
        with open(file_path, 'wb') as file:
            pickle.dump(model, file)
    

    def load_model(self, file_path:str=None, pollutant: str="NO2") -> BaseEstimator: 
        """
        Loads a scikit-learn model from a specified file location.

        This function loads a previously saved scikit-learn model from a `.pkl` file.
        The file is identified based on the provided model name and pollutant type.

        Args:
            model_name (str): The name of the model file to be loaded (without the extension).
            pollutant (str, optional): The pollutant associated with the model, used to 
                                    construct the file name. Defaults to "NO2".
        
        Returns:
            loaded_model (BaseEstimator): The loaded scikit-learn model (e.g., RandomForestRegressor).

        """
        if file_path is None:
            file_path = self.file_path
        with open(file_path, 'rb') as file:
            loaded_model = pickle.load(file)
        return loaded_model
