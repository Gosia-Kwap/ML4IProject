import matplotlib.pyplot as plt
import pandas as pd

class Plotter():
    
    def split__for_features(self, data: pd.DataFrame, truth:bool=False):
        """
        Splits the given DataFrame into two lists, one for NO2 and one for O3.
        
        If truth is False, the function assumes that the DataFrame has two columns
        for each feature, one for the predicted value and one for the true value.
        If truth is True, the function assumes that the DataFrame has two columns,
        one for NO2 and one for O3.
        
        Parameters
        ----------
        data : pd.DataFrame
            The DataFrame to split.
        truth : bool, default=False
            Whether the DataFrame contains the true values or the predicted values.
        
        Returns
        -------
        tuple
            A tuple containing the two lists, one for NO2 and one for O3.
        """
        NO2 = []
        O3 = []
        for x in data:
            if not truth:
                for i in range(0, len(x), 2):
                    NO2.append(x[i])
                    O3.append(x[i+1])
            if truth:
                NO2.append(x[0])
                O3.append(x[1])
                
        return NO2, O3
    
    def plot_pred_vs_true(self, predictions: list, truth: list, feature_name: str, length: int =None):
        """
        Plots the predicted values against the true values for a given feature.
        
        Parameters
        ----------
        predictions : list
            The list of predicted values.
        truth : list
            The list of true values.
        feature_name : str
            The name of the feature.
        length : int, optional
            The length of the lists to plot, by default None.
        """
        if length is None:
            length = len(predictions) -1
        plt.figure(figsize=(12, 6))
        plt.plot(predictions[:length], label=f'Predicted {feature_name}')
        plt.plot(truth[:length], label=f'Actual {feature_name}')
        plt.title(f'{feature_name} Predictions vs Actual')
        plt.legend()
        plt.show()

    def plot_pred_for_days(self, predictions: list, feature_name: str, truth: str=None):
        
        
        """
        Plots the predicted values for a given feature for 3 days.
        
        Parameters
        ----------
        predictions : list
            The list of predicted values.
        feature_name : str
            The name of the feature.
        truth : list, optional
            The list of true values, by default None.
        """
        for i in range(0, 3):
            plt.figure(figsize=(12, 6))
            plt.plot([x[i] for x in predictions], label=f'Predicted {feature_name}')
            if truth is not None:
                truth_day = truth[f'Day_{i+1}']
                plt.plot(truth_day, label=f'Actual {feature_name}')
            plt.title(f'{feature_name} Predictions for day {i+1}')
            plt.legend()
            plt.show()