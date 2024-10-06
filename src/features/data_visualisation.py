import matplotlib.pyplot as plt
import pandas as pd

class Plotter():
    
    def split__for_features(self, data: pd.DataFrame, truth:bool=False):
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
    
    def plot_pred_vs_true(self, predictions, truth, feature_name, length=None):
        if length is None:
            length = len(predictions) -1
        plt.figure(figsize=(12, 6))
        plt.plot(predictions[:length], label=f'Predicted {feature_name}')
        plt.plot(truth[:length], label=f'Actual {feature_name}')
        plt.title(f'{feature_name} Predictions vs Actual')
        plt.legend()
        plt.show()

    def plot_pred_for_days(self, predictions, feature_name, truth=None):
        
        for i in range(0, 3):
            plt.figure(figsize=(12, 6))
            plt.plot([x[i] for x in predictions], label=f'Predicted {feature_name}')
            if truth is not None:
                truth_day = truth[f'Day_{i+1}']
                plt.plot(truth_day, label=f'Actual {feature_name}')
            plt.title(f'{feature_name} Predictions for day {i+1}')
            plt.legend()
            plt.show()