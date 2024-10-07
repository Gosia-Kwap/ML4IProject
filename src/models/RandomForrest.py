from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from sklearn.metrics import mean_squared_error
from sklearn.ensemble import RandomForestRegressor
from src.models.MachineLearningCV import MachineLearningCV

class RFRWalkForwardCV(MachineLearningCV):
    def __init__(self, n_iter=100, n_estimators=100, bootstrap=False, param_dist=None):
        super().__init__(n_iter=n_iter)
        self.base_model = RandomForestRegressor(n_estimators=n_estimators, bootstrap=bootstrap)
        
        # Hyperparameter grid for Randomized Search
        if param_dist is None:
            self.param_dist = {
                'n_estimators': [100, 150, 200, 250],
                'max_depth': [10, 20, 30, 40, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4],
                'max_features': ['sqrt', 'log2', None]
            }
        else:
            self.param_dist = param_dist
