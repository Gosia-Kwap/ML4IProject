from abc import ABC
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from sklearn.metrics import mean_squared_error


class MachineLearningCV(ABC):
    def __init__(self, n_iter=10, base_model=None, param_dist=None):
        self.n_iter = n_iter
        self.base_model = base_model
        self.param_dist = param_dist
        self.best_params = None

    def hyperparameter_tuning(self, X_train, y_train, scoring='neg_mean_squared_error'):
        """
        Perform global hyperparameter tuning on the full training set
        using Randomized Search with a TimeSeriesSplit cross-validation
        strategy.

        Parameters
        ----------
        X_train : array-like of shape (n_samples, n_features)
            The feature data of the training set.
        y_train : array-like of shape (n_samples,)
            The target data of the training set.
        scoring : str, optional
            The evaluation metric to be optimized by the search. Defaults
            to 'neg_mean_squared_error'.

        Returns
        -------
        None
        """
        tscv = TimeSeriesSplit(n_splits=3)
        search_cv = RandomizedSearchCV(estimator=self.base_model,
                                       param_distributions=self.param_dist,
                                       scoring=scoring,
                                       n_iter=self.n_iter,
                                       cv=tscv,
                                       verbose=2,
                                       n_jobs=-1)
        # Perform global hyperparameter tuning on the full training set
        search_cv.fit(X_train, y_train)
        print(f'Best Hyperparameters: {search_cv.best_params_}')
        self.best_params = search_cv.best_params_
        self.base_model.set_params(**self.best_params)

    def walk_forward_validation(self, X, y, n_train, n_val):
        """
        Perform walk-forward validation on the given data using the best hyperparameters found
        in the hyperparameter tuning step.

        Parameters
        ----------
        X : array-like of shape (n_samples, n_features)
            The feature data.
        y : array-like of shape (n_samples,)
            The target data.
        n_train : int
            The number of training samples.
        n_val : int
            The number of validation samples.

        Returns
        -------
        predictions : list
            A list of predictions for each validation set.
        mse_values : list
            A list of mean squared error (MSE) values for each validation set.
        """
        mse_values = [] 
        predictions = []
        if self.best_params is not None:
            self.base_model.set_params(**self.best_params)

        for i in range(0, len(y), n_val):
            train_end = i + n_train
            val_end = train_end + n_val

            if train_end > len(y) or val_end > len(y):
                break

            # Split the data
            X_train, y_train = X[i:train_end], y[i:train_end]
            X_val, y_val = X[train_end:val_end], y[train_end:val_end]

            # Fit the best model on the training set (no hyperparameter search here)
            self.base_model.fit(X_train, y_train)

            # Make predictions on the validation set
            y_pred = self.base_model.predict(X_val)

            # Calculate MSE and store it
            mse = mean_squared_error(y_val, y_pred)
            mse_values.append(mse)
            predictions.append(y_pred)
            print(f'MSE for fold starting at index {i}: {mse}')

        return predictions, mse_values
    
    def fit(self, X, y):
        """
        Fit the base model to the provided data.

        Parameters
        ----------
        X : array-like of shape (n_samples, n_features)
            The feature data to train the model.
        y : array-like of shape (n_samples,)
            The target data corresponding to the training samples.

        Returns
        -------
        None
        """
        self.base_model.fit(X, y)
        
    def predict(self, X):
        """
        Make predictions on the given feature data.

        Parameters
        ----------
        X : array-like of shape (n_samples, n_features)
            The feature data to make predictions on.

        Returns
        -------
        predictions : array-like of shape (n_samples,)
            The predicted values for the given feature data.
        """
        return self.base_model.predict(X)

    
    
        