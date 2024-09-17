import numpy as np
import seaborn as sns
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec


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
        sns.lineplot(x='hour', y='NO2', hue='day', data=df_all, ax=ax0,
                    errorbar='sd', palette="Reds", legend=False)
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
        sns.lineplot(x='hour', y='NO2', data=df_all, ax=ax_bottom1, errorbar='sd', color="red")
        ax_bottom1.set_title('Hourly Variation of NO₂')
        ax_bottom1.set_xlabel('Hour')
        ax_bottom1.set_ylabel('NO₂ (µg/m³)')
        ax_bottom1.set_xticks([0, 6, 12, 18, 23])
        ax_bottom1.grid(True)

        # Bottom-middle graph: Monthly variation
        ax_bottom2 = fig.add_subplot(gs_bottom[0, 1])
        sns.lineplot(x='month', y='NO2', data=df_all, ax=ax_bottom2, errorbar='sd', color="red")
        ax_bottom2.set_title('Monthly Variation of NO₂')
        ax_bottom2.set_xlabel('Month')
        ax_bottom2.set_ylabel('NO₂ (µg/m³)')
        ax_bottom2.set_xticks(range(1, 13))
        ax_bottom2.set_xticklabels(['j', 'f', 'm', 'a', 'm', 'j', 'j', 'a', 's', 'o', 'n', 'd'])
        ax_bottom2.grid(True)

        # Bottom-right graph: Weekly variation
        ax_bottom3 = fig.add_subplot(gs_bottom[0, 2])
        sns.lineplot(x='day', y='NO2', data=df_all, ax=ax_bottom3, errorbar='sd', color="red")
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

    def a_plot_overtime(self, data, stations):
        df_all = data.groupby('timestamp_measured').mean(numeric_only=True).reset_index()

        # Convert the timestamp column to datetime
        df_all['timestamp_measured'] = pd.to_datetime(df_all['timestamp_measured'])
        
        # Extract time components from the datetime column
        df_all['hour'] = df_all['timestamp_measured'].dt.hour
        df_all['day'] = df_all['timestamp_measured'].dt.dayofweek
        df_all['month'] = df_all['timestamp_measured'].dt.month
        
        # Create a mapping for the days of the week in Dutch
        day_labels = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        df_all['day_name'] = df_all['day'].map({i: day_labels[i] for i in range(7)})
        
        # Set up the FacetGrid to plot the hourly NO2 concentration by day of the week
        g = sns.FacetGrid(df_all, col='day_name', col_wrap=7, height=3, aspect=1.2, sharey=True)
        g.map(sns.lineplot, 'hour', 'NO2', ci='sd', color='red')
        
        # Customize the labels and titles to match the image
        g.set_axis_labels("hour", "NO₂")
        g.set_titles(col_template="{col_name}")
        g.set(xticks=[0, 6, 12, 18, 23])
        g.fig.subplots_adjust(top=0.9)
        
        # Add a common title for the top part
        plt.subplots_adjust(hspace=0.4)  # Adjust vertical spacing
        plt.show()

        # Bottom part: Monthly and Weekly variation plots (optional, if you still need them)
        fig, axs = plt.subplots(1, 3, figsize=(12, 4))

        # Bottom-left graph: Overall hourly variation
        sns.lineplot(x='hour', y='NO2', data=df_all, ax=axs[0], errorbar='sd', color="red")
        axs[0].set_title('Hourly Variation of NO₂')
        axs[0].set_xlabel('Hour')
        axs[0].set_ylabel('NO₂ (µg/m³)')
        axs[0].set_xticks([0, 6, 12, 18, 23])
        axs[0].grid(True)

        # Bottom-middle graph: Monthly variation
        sns.lineplot(x='month', y='NO2', data=df_all, ax=axs[1], errorbar='sd', color="red")
        axs[1].set_title('Monthly Variation of NO₂')
        axs[1].set_xlabel('Month')
        axs[1].set_ylabel('NO₂ (µg/m³)')
        axs[1].set_xticks(range(1, 13))
        axs[1].set_xticklabels(['j', 'f', 'm', 'a', 'm', 'j', 'j', 'a', 's', 'o', 'n', 'd'])
        axs[1].grid(True)

        # Bottom-right graph: Weekly variation
        sns.lineplot(x='day', y='NO2', data=df_all, ax=axs[2], errorbar='sd', color="red")
        axs[2].set_title('Weekly Variation of NO₂')
        axs[2].set_xlabel('Weekday')
        axs[2].set_ylabel('NO₂ (µg/m³)')
        axs[2].set_xticks(range(7))
        axs[2].set_xticklabels(['mo', 'tu', 'wed', 'thu','fri','sat','sun'])
        axs[2].grid(True)

        # Adjust layout to prevent overlap
        plt.tight_layout()
        plt.show()