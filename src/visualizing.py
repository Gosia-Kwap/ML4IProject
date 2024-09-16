import numpy as np
import seaborn as sns
import pandas as pd
import matplotlib.pyplot as plt

class Visualize():
    def correlation_matrix(self, df, station_ids):

        plt.figure(figsize=(10, 8 * (len(station_ids)+1)))
        for i, station_id in enumerate(station_ids):
        
            # Current station
            df_station = df[df['station_number'] == station_id]
            pollutants = pd.DataFrame()

            # Select numerical columns
            pollutants = df_station.select_dtypes(include=np.number) 
        
            # Subplot for the current station
            plt.subplot(len(station_ids)+1, 1, i + 1)
            plt.title(f"{station_id}")
            sns.heatmap(pollutants.corr(), annot=True, fmt='.2f')
        
        # Subplot for all the stations
        plt.subplot(len(station_ids) +1, 1, len(station_ids) + 1)
        plt.title("All stations")
        sns.heatmap(df.select_dtypes(include=np.number).corr(), annot=True, fmt='.2f')
            
        plt.tight_layout()  
        plt.show()
    
    def histograms(self, data):
        data.hist(bins=50, figsize=(20,15))
        plt.show()
    
    def overtime_change(self,df):
        hourly_mean = df.groupby('timestamp_measured').mean(numeric_only=True).reset_index()

        numeric_cols = hourly_mean.select_dtypes(include=np.number).columns 
        num_plots = len(numeric_cols)

        fig, axes = plt.subplots(num_plots, 1, figsize=(8, 6 * num_plots), sharex=True)

        # Loop through each numeric column and plot in its own subplot
        for i, col in enumerate(numeric_cols):
            axes[i].plot(hourly_mean['timestamp_measured'], hourly_mean[col])
            axes[i].set_title(f"{col} over Time")
            axes[i].set_ylabel(col)

        axes[-1].set_xlabel('timestamp_measured')

        # Save the mean data to a CSV file
        file_path = f'./data/processed/mean_data.csv'
        hourly_mean.to_csv(file_path, index=False)

        # Adjust the layout and show the plot
        plt.tight_layout()
        plt.show()