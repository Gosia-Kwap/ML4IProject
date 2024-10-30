import pandas as pd
import numpy as np
import os
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from datetime import timedelta
from datetime import datetime as dt
import pickle


class GenerateMetrics():
    def __init__(self, scaler_file: str = 'models/scaler', root = os.getcwd(), feature_name = 'NO2'):
        """
        Initializes the GenerateMetrics class with specified scaler file, root directory, and feature name.

        Parameters
        ----------
        scaler_file : str, optional
            The base path for the scaler file, by default 'models/scaler'. The actual path will be appended with the feature name and '.pkl'.
        root : str, optional
            The root directory path where data is stored, by default the current working directory.
        feature_name : str, optional
            The name of the feature or pollutant, by default 'NO2'. This is used to differentiate scaler files for different pollutants.
        """
        self.scaler_file =f'{scaler_file}_{feature_name}.pkl'
        self.root = root

    # 1. Load predictions and actual values after training ended
    def load_prediction_data(self,pollutant: str = 'NO2'):
        """
        Loads the prediction data for a given pollutant.

        Parameters
        ----------
        pollutant : str
            The name of the pollutant to load the predictions for.

        Returns
        -------
        pred_deploy : pd.DataFrame
            The prediction data for the given pollutant.
        actual_values : pd.DataFrame
            The actual values data for the given pollutant.
        """
        root = self.root
        pred_deploy = pd.read_csv(os.path.join(root, 'app', 'data', f'predictions_{pollutant}.csv'))
        actual_values = pd.read_csv(os.path.join(root, 'app', 'data', 'merged.csv'))

        pred_deploy['predicted_on'] = pd.to_datetime(pred_deploy['predicted_on'])
        actual_values['date'] = pd.to_datetime(actual_values['date'])
        pred_deploy = pred_deploy.loc[pred_deploy['predicted_on'] >= pd.to_datetime('2024-09-09')]
        actual_values = actual_values.loc[actual_values['date'] >= pd.to_datetime('2024-09-09')]

        return pred_deploy, actual_values

    # 2. Prepare data by setting date formats and indexing
    def prepare_data(self, df: pd.DataFrame, date_column: str, pollutant: str = None):
        """
        Prepare data by setting date formats and indexing.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to prepare.
        date_column : str
            The column name of the date column.
        pollutant : str, optional
            The column name of the pollutant column to select, by default None.

        Returns
        -------
        pd.DataFrame
            The prepared DataFrame.
        """
        df[date_column] = pd.to_datetime(df[date_column]).dt.date
        if pollutant:
            df = df[['date', pollutant]]
        df.index = df['date']
        return df

    # 4. Load existing metrics data
    def load_existing_metrics(self, path: str):
        
        """
        Loads existing metrics data from a given path.

        Parameters
        ----------
        path : str
            The path to the existing metrics data CSV file.

        Returns
        -------
        metrics_df : pd.DataFrame
            The loaded metrics data DataFrame.
        existing_dates : set
            A set of existing dates in the metrics data.

        Notes
        -----
        If the file does not exist, a new DataFrame with the required columns is created, and an empty set is returned.
        """
        try:
            metrics_df = pd.read_csv(path)
            existing_dates = set(pd.to_datetime(metrics_df['date']).dt.date)
        except FileNotFoundError:
            metrics_df = pd.DataFrame(columns=['date', 'MSE', 'MAE', 'R2', 'Huber'])
            existing_dates = set()
        return metrics_df, existing_dates

    def generate_true_labels(self, current_pred: str, actual_values: pd.DataFrame, pollutant: str):
        """
        Generate true labels for the given predictions.

        Parameters
        ----------
        current_pred : pd.DataFrame
            The DataFrame of predictions.
        actual_values : pd.DataFrame
            The DataFrame of actual values.
        pollutant : str
            The name of the pollutant.

        Returns
        -------
        truth : list
            A list of true labels.
        predictions : list
            A list of predictions.
        """
        current_pred = current_pred.reset_index(drop=True) 
        actual_values = actual_values.reset_index(drop=True)
        truth = []
        predictions = []

        for pred_date, group in current_pred.groupby('date'):
            actual_values['date'] = pd.to_datetime(actual_values['date']).dt.date
            pred_date = dt.strptime(pred_date, "%Y-%m-%d").date()
            actual_value_row = actual_values[actual_values['date'] == pred_date]

            if not actual_value_row.empty:

                actual_value = actual_value_row[pollutant].values[0]
                truth.extend([actual_value] * len(group))
                
                predictions.extend(group[pollutant].values)
        return truth, predictions


    def huber_loss(self, y_true: list, y_pred: list, delta: float=0.2):
        """
        Calculate the Huber loss between true and predicted values.

        The Huber loss is less sensitive to outliers in data than squared error loss. 
        It is defined as squared error for small errors and linear error for large errors.

        Parameters
        ----------
        y_true : list
            The list of true values.
        y_pred : list
            The list of predicted values.
        delta : float, optional
            The threshold at which to switch between squared and linear loss, by default 0.2.

        Returns
        -------
        float
            The mean Huber loss value.
        """
        y_true = np.array(y_true)
        y_pred = np.array(y_pred)
        error = y_true - y_pred
        is_small_error = np.abs(error) <= delta
        squared_loss = 0.5 * np.square(error)
        linear_loss = delta * (np.abs(error) - 0.5 * delta)
        loss = np.where(is_small_error, squared_loss, linear_loss)
        return np.mean(loss)


    def scaler(self, pollutant: str, predictions: list, truth: list):
        """
        Scale predictions and truth values between 0 and 1 using the loaded scaler.

        Parameters
        ----------
        pollutant : str
            The name of the pollutant to scale.
        predictions : list
            The list of predicted values.
        truth : list
            The list of true values.

        Returns
        -------
        tuple
            A tuple containing the scaled list of true values and the scaled list of predicted values.
        """
        scaler_path = self.scaler_file
        if pollutant == 'NO2':
            scaler = pickle.load(open(scaler_path, 'rb'))
            idx = 0
        elif pollutant == 'O3':
            scaler = pickle.load(open(scaler_path, 'rb'))
            idx = 2
        feature_min = scaler.data_min_[idx]
        feature_max = scaler.data_max_[idx]
        denominator = feature_max - feature_min
        scaled_pred = (predictions - feature_min)/denominator
        scaled_truth = (truth - feature_min)/denominator

        return scaled_truth, scaled_pred


    # 5. Calculate daily metrics
    def add_missing_metrics(self,pred_deploy: pd.DataFrame, actual_values: pd.DataFrame, existing_dates: set, pollutant: str):
        """
        Calculate daily metrics for predictions and fill in missing dates.

        This method iterates through unique prediction dates, checks if they exist in the given set of existing dates, and if not, it computes the true labels and predictions for that date. It then scales the predictions and truth values, calculates various metrics, and stores them in a dictionary.

        Parameters
        ----------
        pred_deploy : pd.DataFrame
            The DataFrame containing prediction data with a 'predicted_on' date column.
        actual_values : pd.DataFrame
            The DataFrame containing actual values for the pollutant.
        existing_dates : set
            A set of dates for which metrics already exist.
        pollutant : str
            The name of the pollutant for which to calculate metrics.

        Returns
        -------
        dict
            A dictionary with dates as keys and lists of calculated metrics 
            (MSE, MAE, R2, Huber) as values for those dates.
        """
        daily_metric = {}
        for pred_date in pred_deploy['predicted_on'].unique():
            if pred_date in existing_dates:
                continue
            current_pred = pred_deploy[pred_deploy['predicted_on'] <= pred_date]
            truth, predictions = self.generate_true_labels(current_pred, actual_values, pollutant)   

            truth = self.scaler(pollutant, predictions, truth)
            predictions = self.scaler(pollutant, predictions, predictions)

            if truth and predictions:
                daily_metric[pred_date] = [
                    mean_squared_error(truth, predictions),
                    mean_absolute_error(truth, predictions),
                    r2_score(truth, predictions),
                    self.huber_loss(truth, predictions)
                ]
        return daily_metric


    # 6. Save metrics to CSV
    def save_metrics(self,metrics_df: pd.DataFrame, path: str):
        """
        Saves the calculated metrics to a CSV file.

        Parameters
        ----------
        metrics_df : pd.DataFrame
            A DataFrame containing the calculated metrics.
        path : str
            The path to the file where the metrics should be saved.

        Returns
        -------
        pd.DataFrame
            The DataFrame containing the calculated metrics.
        """
        if not os.path.exists(path):
            metrics_df.to_csv(path, index=False)
        else:
            metrics_df.to_csv(path, mode='a', header=False, index=False)
        return metrics_df

    # Main function
    def generate_metric(self, pollutant: str):
        """
        Generates metrics for a given pollutant.

        This method loads prediction and actual data for a given pollutant, computes the daily metrics, and saves them to a CSV file.

        Parameters
        ----------
        pollutant : str
            The name of the pollutant for which to generate metrics.
        """
        root = self.root
        path = os.path.join(root, 'app', 'data', f'metrics_results_{pollutant}.csv')
        pred_deploy, actual_values = self.load_prediction_data(pollutant)
        actual_values = self.prepare_data(actual_values, 'date', pollutant)
        pred_deploy = self.prepare_data(pred_deploy, 'predicted_on')
        metrics_df, existing_dates = self.load_existing_metrics(path)
        
        # Compute daily metrics and save them
        daily_metric = self.add_missing_metrics(pred_deploy, actual_values, existing_dates, pollutant)
        metrics_df = pd.DataFrame.from_dict(daily_metric, orient='index', columns=['MSE', 'MAE', 'R2', 'Huber']).reset_index()
        metrics_df.rename(columns={'index': 'date'}, inplace=True)
        self.save_metrics(metrics_df, path)
