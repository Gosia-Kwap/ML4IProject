import numpy as np
import seaborn as sns
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches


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

    def plot_overtime(self, data, stations):
        df_all = data.groupby('timestamp_measured').mean(numeric_only=True).reset_index()

        # Convert the timestamp column to datetime
        df_all['timestamp_measured'] = pd.to_datetime(df_all['timestamp_measured'])
        
        # Extract time components from the datetime column
        df_all['hour'] = df_all['timestamp_measured'].dt.hour
        df_all['day'] = df_all['timestamp_measured'].dt.dayofweek
        df_all['month'] = df_all['timestamp_measured'].dt.month
        
        # Set up the overall figure with gridspec (1 large plot on top, 3 below)
        fig = plt.figure(figsize=(12, 10))
        
        # Create a grid spec for 2 rows, with the top row taking more height
        gs = gridspec.GridSpec(2, 1, height_ratios=[2, 1])
        
        # First plot spans the top row (Hourly NO2 concentration by day of the week)
        ax0 = fig.add_subplot(gs[0])
        sns.lineplot(x='hour', y='NO2', hue='day', data=df_all, ax=ax0, palette="Reds", legend=False)
        ax0.set_title('NO₂ Concentration by Hour and Day of the Week')
        ax0.set_xlabel('Hour')
        ax0.set_ylabel('NO₂ (µg/m³)')
        ax0.set_xticks([0, 6, 12, 18, 23])
        ax0.set_xticklabels(['0', '6', '12', '18', '23'])
        ax0.grid(True)

        # Set custom ticks and labels for days of the week (in Dutch)
        day_labels = ['maandag', 'dinsdag', 'woensdag', 'donderdag', 'vrijdag', 'zaterdag', 'zondag']
        ax0.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=7, labels=day_labels)

        # Create a GridSpec for the second row, which contains three columns
        gs_bottom = gridspec.GridSpecFromSubplotSpec(1, 3, subplot_spec=gs[1])

        # Bottom-left graph: Overall hourly variation
        ax_bottom1 = fig.add_subplot(gs_bottom[0, 0])
        sns.lineplot(x='hour', y='NO2', data=df_all, ax=ax_bottom1, color="red")
        ax_bottom1.set_title('Hourly Variation of NO₂')
        ax_bottom1.set_xlabel('Hour')
        ax_bottom1.set_ylabel('NO₂ (µg/m³)')
        ax_bottom1.set_xticks([0, 6, 12, 18, 23])
        ax_bottom1.grid(True)

        # Bottom-middle graph: Monthly variation
        ax_bottom2 = fig.add_subplot(gs_bottom[0, 1])
        sns.lineplot(x='month', y='NO2', data=df_all, ax=ax_bottom2,  color="red")
        ax_bottom2.set_title('Monthly Variation of NO₂')
        ax_bottom2.set_xlabel('Month')
        ax_bottom2.set_ylabel('NO₂ (µg/m³)')
        ax_bottom2.set_xticks(range(1, 13))
        ax_bottom2.set_xticklabels(['j', 'f', 'm', 'a', 'm', 'j', 'j', 'a', 's', 'o', 'n', 'd'])
        ax_bottom2.grid(True)

        # Bottom-right graph: Weekly variation
        ax_bottom3 = fig.add_subplot(gs_bottom[0, 2])
        sns.lineplot(x='day', y='NO2', data=df_all, ax=ax_bottom3, color="red")
        ax_bottom3.set_title('Weekly Variation of NO₂')
        ax_bottom3.set_xlabel('Weekday')
        ax_bottom3.set_ylabel('NO₂ (µg/m³)')
        ax_bottom3.set_xticks(range(7))
        ax_bottom3.set_xticklabels(day_labels)
        ax_bottom3.grid(True)

        # Adjust layout to prevent overlap
        plt.tight_layout()
        
        # Show the plot
        plt.show()

    def get_season(self, month):
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Fall'
    

    def a_plot_overtime(self, data, pollutant):
        df_all = data.groupby('timestamp_measured').mean(numeric_only=True).reset_index()

        # Convert the timestamp column to datetime
        df_all['timestamp_measured'] = pd.to_datetime(df_all['timestamp_measured'])
        
        # Extract time components from the datetime column
        df_all['day'] = df_all['timestamp_measured'].dt.dayofweek
        df_all['month'] = df_all['timestamp_measured'].dt.month

        # Define colors for the seasons
        season_colors = {'Winter': 'blue', 'Spring': 'green', 'Summer': 'yellow', 'Fall': 'coral'}

        # Create a 1x3 subplot layout
        fig, axs = plt.subplots(1, 2, figsize=(12, 4))

        # Plot for Monthly variation with background shading based on the season
        for month in range(1, 13):
            season = self.get_season(month)
            axs[0].axvspan(month - 0.5, month + 0.5, facecolor=season_colors[season], alpha=0.3)

        # Plot the Monthly variation of the pollutant
        sns.lineplot(x='month', y=pollutant, data=df_all, ax=axs[0], errorbar = None, color="red")
        axs[0].set_title(f'Monthly Variation of {pollutant}')
        axs[0].set_xlabel('Month')
        axs[0].set_ylabel(f'{pollutant} (µg/m³)')
        axs[0].set_xticks(range(1, 13))
        axs[0].set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
        axs[0].tick_params(axis='x', rotation=90)
        axs[0].grid(True)

        # Plot the Weekly variation of the pollutant
        sns.lineplot(x='day', y=pollutant, data=df_all, ax=axs[1], errorbar = None, color="red")
        axs[1].set_title(f'Weekly Variation of {pollutant}')
        axs[1].set_xlabel('Weekday')
        axs[1].set_ylabel(f'{pollutant} (µg/m³)')
        axs[1].set_xticks(range(7))
        axs[1].set_xticklabels(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
        axs[1].grid(True)

        # Adjust layout to prevent overlap
        plt.tight_layout()

        # Add legend for seasons, placing it in the first axis and outside the plot
        handles = [mpatches.Patch(color=color, label=season) for season, color in season_colors.items()]
        axs[0].legend(handles=handles, title="Seasons", loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=4)



        # Show the plot without any unnecessary warnings or errors
        plt.show()