import matplotlib.pyplot as plt
import pandas as pd

class Plotter():
    
    def split__for_features(data: pd.DataFrame):
        NO2 = []
        O3 = []
        for x in data:
            for i in range(0, len(x), 2):
                NO2.append(x[i])
                O3.append(x[i+1])
                
        return NO2, O3
    
    def plot_pred_vs_true(predictions, truth, feature_name, length=None):
        if length is None:
            length = len(predictions) -1
        plt.figure(figsize=(12, 6))
        plt.plot(predictions[:length], label=f'Predicted {feature_name}')
        plt.plot(truth[:length], label=f'Actual {feature_name}')
        plt.title(f'{feature_name} Predictions vs Actual')
        plt.legend()
        plt.show()

    def plot_pred_for_days(predictions, feature_name, truth=None):
        
        for i in range(0, 3):
            plt.figure(figsize=(12, 6))
            plt.plot(predictions[i], label=f'Predicted {feature_name}')
            if truth is not None:
                plt.plot(truth[i], label=f'Actual {feature_name}')
            plt.title(f'{feature_name} Predictions for day {i+1}')
            plt.legend()
            plt.show()