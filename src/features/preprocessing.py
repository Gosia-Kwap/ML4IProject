import pandas as pd
import holidays
import numpy as np
from scipy import stats
from datetime import date
from dateutil.relativedelta import relativedelta

class Preprocessing():
    def __init__(self):
        pass

    def prevent_leaking_from_lagging(self, df:pd.DataFrame, testing_months:list, starting_date:date):
        lagging_date = starting_date - relativedelta(years=5)
        last_ten_years = df[df['date'] > lagging_date]
        leaking_df = last_ten_years[last_ten_years['date'].dt.month.isin(testing_months)]
        omitted_df = df.drop(leaking_df.index)
        return omitted_df

    def split(self, df:pd.DataFrame, train: int = 70, eval: int = 20, test: int = 10):
        try:
            train + eval + test == 100
        except:
            raise ValueError("The train, eval and test percentages don't add up to 100")
        
        testing_months = [4, 7, 10, 12]
        df['date'] = pd.to_datetime(df['date'])

        # Change depending on which lagging value is used
        starting_date = df['date'].iloc[0]
        rows = len(df)

        train_idx = int(train/100 * rows)
        eval_size = int((eval)/100 * rows)
        eval_idx = train_idx + eval_size
        all_train_df = df[: train_idx]
        all_eval_df = df[train_idx:eval_idx]
        all_test_df = df[eval_idx:]

        train_df = self.prevent_leaking_from_lagging(all_train_df, testing_months, starting_date)
        eval_df = self.prevent_leaking_from_lagging(all_eval_df, testing_months, starting_date)

        # Only the months April, July, October, and December are in the test set
        test_df = all_test_df.loc[all_test_df['date'].dt.month.isin(testing_months)]

        return train_df, eval_df, test_df

    def standardize(self, df: pd.DataFrame):
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].astype(float)
        
        numeric_df = df.loc[:, numeric_cols]
        standardized_df = (numeric_df - numeric_df.mean()) / numeric_df.std()

        df.loc[:, numeric_cols] = standardized_df
        return df
    
    def _get_season(self,month: int):
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Autumn'
        
    def add_id_working_day_column(self,df: pd.DataFrame, country_code:str = 'NL'):
    
        df['date'] = pd.to_datetime(df['date'])

        # Get the list of public holidays for the specified country
        public_holidays = holidays.country_holidays(country_code)

        # Determine if the date is a working day (Monday-Friday)
        df['is_working_day'] = df['date'].dt.day_name().isin(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']).astype(int)

        # Check if the date is a public holiday
        df['is_public_holiday'] = df['date'].dt.date.apply(lambda x: 1 if x in public_holidays else 0)

        # Adjust is_working_day: If it's a public holiday, it's not a working day (even if it's a weekday)
        df['is_working_day'] = df.apply(lambda row: 0 if row['is_public_holiday'] == 1 else row['is_working_day'], axis=1)

        # Drop the 'is_public_holiday' column if not needed
        df.drop(columns=['is_public_holiday'], inplace=True)

        return df
    
    def add_lagging_weighted_average(self,df: pd. DataFrame, feature_columns: list, years: int = 10, weight_decay:int = 0.9):
        """
        Adds lagging weighted average for the specified features over the same date in previous years.
        """
        df = df.copy()
        df.index = df['date']
        lagging_features = pd.DataFrame(index=df.index)

        for feature in feature_columns:
            weighted_avg = pd.Series(0, index=df.index, dtype='float64')
            for i, current_date in enumerate(df.index):
                total_weight = 0
                weighted_sum = 0
                
                for year_offset in range(1, years + 1):
                    past_date = current_date - pd.DateOffset(years=year_offset)
                    if past_date in df.index:
                        weight = weight_decay ** year_offset
                        
                        weighted_sum += df.loc[past_date, feature] * weight
                        total_weight += weight
                if total_weight > 0:
                    weighted_avg.iloc[i] = weighted_sum / total_weight
                else:
                    weighted_avg.iloc[i] = df.loc[current_date, feature]

            lagging_features[f'{feature}_lagging_avg_{years}y'] = weighted_avg

        df_with_lagging_avg = pd.concat([df, lagging_features], axis=1)
        
        return df_with_lagging_avg


    def remove_outliers_zscore(self, data:pd.DataFrame, significant_features: list, threshold:int=3):
        # Ensure all columns are numeric
        data = data.apply(pd.to_numeric, errors='coerce')
        
        # Calculate Z-scores for the significant features
        z_scores = np.abs(stats.zscore(data[significant_features], nan_policy='omit'))
        outlier_mask = z_scores > threshold
        outlier_counts = np.sum(outlier_mask, axis=1)
        
        # Keep rows with no more than one outlier in significant features
        cleaned_data = data[(outlier_counts != 1)]
        
        # Print the number of removed rows 
        removed_rows = len(data) - len(cleaned_data)
        print(f"Removed {removed_rows} rows with singular significant outlier.")
        
        return cleaned_data

    def uncorrelated_features(self, df: pd.DataFrame, target_columns: list):
        top_features = []
        for target in target_columns:   
            correlations = df.corr()[target].abs()
            correlated_features = correlations[correlations > 0.5].index
            top_features.extend(correlated_features)

        return list(set(top_features))

    def add_rolling_average(self, df:pd.DataFrame, window: int=7, exclude_columns: list = None):
        if exclude_columns is None:
            exclude_columns = []

        columns_to_include = [col for col in df.columns if col not in exclude_columns]
        rolling_df = df[columns_to_include].rolling(window=window, min_periods=1).mean()
        rolling_df = rolling_df.add_suffix(f'_rolling_avg_{window}d')
        df_with_rolling_avg = pd.concat([df, rolling_df], axis=1)
        
        return df_with_rolling_avg

    def add_season(self, df: pd.DataFrame):
        df['date'] = pd.to_datetime(df['date'])
        df['season'] = df['date'].dt.month.apply(self._get_season)
        df = pd.get_dummies(df, columns=['season'], prefix='is')
        return df
    
    def feature_engineering_pipeline(self, df: pd.DataFrame):
        # df = pd.read_csv('../data/processed/merged/merged_first.csv')
        target_columns = ['NO2', 'O3']

        #getting the season
        df = self.add_season(df)

        # adding holiday
        df = self.add_id_working_day_column(df)

        #lagging average
        df = self.add_lagging_weighted_average(df, target_columns, years=10, weight_decay=0.9)

        # design dataset with only relevant columns (without date, timestampt, YYYYMMDD,# stn)
        df = df.drop(['date', 'timestamp_measured', 'YYYYMMDD', '# STN'], axis=1)

        # Convert categorical columns to one-hot encoding
        bool_cols = df.select_dtypes(include=['bool']).columns
        df[bool_cols] = df[bool_cols].astype(int)
       
        # removing outliers
        significant_features = self.uncorrelated_features(df, target_columns)
        df = self.remove_outliers_zscore(df, significant_features)

        # Remove features that are too coorelated or not relevant
        df.columns = df.columns.str.strip()
        df.drop(['PM25','FHVEC', 'FG', 'DR', 'NG', 'FHX', 'FHXH', 'FHN', 'FHNH', 'FXX', 'FXXH', 'TN', 'TNH', 'TX', 'TXH', 'T10N', 'SQ', 'RHX', 'RHXH', 'PX', 'PXH', 'PN', 'PNH', 'VVNH', 'VVXH', 'UX', 'UXH', 'UN', 'UNH', 'EV24'], axis=1, inplace=True)

        # add rolling averages
        df = self.add_rolling_average(df, window=7, exclude_columns=['is_working_day', 'is_Winter', 'is_Spring', 'is_Summer', 'is_Autumn', 'NO2_lagging_avg_10y', 'O3_lagging_avg_10y'])

        return df
