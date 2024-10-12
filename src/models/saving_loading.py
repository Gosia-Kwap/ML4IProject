import os
import joblib
from sklearn.base import BaseEstimator



def save_model(model: BaseEstimator, model_name:str, pollutant: str="NO2"):
    """
    Saves a given machine learning model to a specified file location.

    This function saves a scikit-learn model (or any compatible model) to a 
    `.joblib` file. The file is named based on the provided model name and pollutant.
    The saved model can be loaded later for predictions or further training.

    Args:
        model: The machine learning model to be saved (e.g., RandomForestRegressor).
        model_name (str): The name to use when saving the model file.
        pollutant (str, optional): The pollutant associated with the model, used to 
                                   differentiate models. Defaults to "NO2".
    
    Returns:
        None
    """
    root = os.path.dirname(os.path.dirname(os.getcwd()))
    file_path = (root + f"/ML4IProject/src/models/{model_name}_{pollutant}.joblib")
    joblib.dump(model, file_path)

def load_model(model_name: str, pollutant: str="NO2") -> BaseEstimator: 
    """
    Loads a scikit-learn model from a specified file location.

    This function loads a previously saved scikit-learn model from a `.joblib` file.
    The file is identified based on the provided model name and pollutant type.

    Args:
        model_name (str): The name of the model file to be loaded (without the extension).
        pollutant (str, optional): The pollutant associated with the model, used to 
                                   construct the file name. Defaults to "NO2".
    
    Returns:
        loaded_model (BaseEstimator): The loaded scikit-learn model (e.g., RandomForestRegressor).

    """
    root = os.path.dirname(os.path.dirname(os.getcwd()))
    file_path = (root + f"/ML4IProject/src/models/{model_name}_{pollutant}.joblib")
    loaded_model = joblib.load(file_path)
    return loaded_model
