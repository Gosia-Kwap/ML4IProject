from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from sklearn.multioutput import MultiOutputRegressor
from sklearn.metrics import mean_absolute_error
import numpy as np
from sklearn.metrics import make_scorer
from src.models.MachineLearningCV import MachineLearningCV
import pandas as pd

def huber_loss(y_true: np.array, y_pred:np.array, delta:int=1.0):
    
    """
    Calculate the Huber loss between true and predicted values.
    
    The Huber loss is less sensitive to outliers in data than squared error loss. 
    It is defined as squared error for small errors and linear error for large errors.
    
    Parameters
    ----------
    y_true : array
        The array of true values.
    y_pred : array
        The array of predicted values.
    delta : float, optional
        The threshold at which to switch between squared and linear loss, by default 1.0.
        
    Returns
    -------
    float
        The mean Huber loss value.
    """
    error = y_true - y_pred
    is_small_error = np.abs(error) <= delta
    squared_loss = 0.5 * np.square(error)
    linear_loss = delta * (np.abs(error) - 0.5 * delta)
    return np.mean(np.where(is_small_error, squared_loss, linear_loss))


class GradientBoostingRegressorCV(MachineLearningCV):
    def __init__(self, n_iter:int=10, loss:str='huber', param_dist:dict=None):
        """
        Initializes the GradientBoostingRegressorCV class with specified parameters.

        Parameters
        ----------
        n_iter : int, optional
            The number of parameter settings that are sampled in the randomized search, by default 10.
        loss : str, optional
            The loss function to be optimized, by default 'huber'.
        param_dist : dict, optional
            The dictionary with parameters names (string) as keys and lists of parameter settings to try as values,
            by default None, which uses a predefined parameter grid.
        """
        super().__init__(n_iter=n_iter)
        self.base_model = MultiOutputRegressor(GradientBoostingRegressor(loss=loss))
        
        self.scorer = make_scorer(huber_loss)
        
        # Hyperparameter grid for Randomized Search
        if param_dist is None:
            self.param_dist = {
                'n_estimators': [100, 150, 200, 250],
                'max_depth': [3, 5, 10, 20],
                'learning_rate': [0.01, 0.1, 0.2, 0.3],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4],
                'subsample': [0.7, 0.8, 0.9, 1.0]
            }
    
    
    def walk_forward_validation(self, X: pd.DataFrame, y: pd.Series, n_train: int, n_val: int):
        """
        Perform walk-forward validation on the given data.

        Parameters
        ----------
        X : pandas.DataFrame
            The feature data.
        y : pandas.Series
            The target data.
        n_train : int
            The number of training samples.
        n_val : int
            The number of validation samples.

        Returns
        -------
        predictions : list
            A list of predictions for each validation set.
        mae_values : list
            A list of MAE values for each validation set.
        """
        model = self.base_model
        tscv = TimeSeriesSplit(n_splits=3)
        mae_values = [] 
        predictions = []

        # Walk-forward validation
        for i in range(0, len(y), n_val):
            train_end = i + n_train
            val_end = train_end + n_val

            # Check if we have enough data
            if train_end > len(y) or val_end > len(y):
                break

            # Split the data
            X_train, y_train = X[i:train_end], y[i:train_end]
            X_val, y_val = X[train_end:val_end], y[train_end:val_end]

            # Hyperparameter tuning using Randomized Search
            search_cv = RandomizedSearchCV(estimator=model,
                                           param_distributions=self.param_dist,
                                           scoring=self.scorer,
                                           n_iter=self.n_iter,
                                           cv=tscv,
                                           verbose=2,
                                           n_jobs=-1)

            # Fit the model on the training set
            search_cv.fit(X_train, y_train)

            # Make predictions on the validation set
            y_pred = search_cv.predict(X_val)

            # Calculate MAE and store it
            mae = mean_absolute_error(y_val, y_pred)
            mae_values.append(mae)
            predictions.append(y_pred)
            print(f'MAE for fold starting at index {i}: {mae}')
            print(f'Best Hyperparameters: {search_cv.best_params_}')
            self.base_model = search_cv.best_estimator_

        return predictions, mae_values