import pandas as pd
import holidays
import numpy as np
from scipy import stats
from datetime import date, timedelta
from sktime.transformations.series.lag import Lag
from dateutil.relativedelta import relativedelta
import os

from zmq import EVENT_CLOSE_FAILED


class Preprocessing():
    def __init__(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        raw_data = os.path.join(root, 'data', 'raw', 'merged.csv')
        self._raw = pd.read_csv(raw_data)
        self._raw.columns = self._raw.columns.str.strip()

    def split(self, df:pd.DataFrame, train: int = 70, eval: int = 20, test: int = 10, testing_months: list = [i + 1 for i in range(12)]):
        try:
            train + eval + test == 100
        except:
            raise ValueError("The train, eval and test percentages don't add up to 100")
        
        df['date'] = pd.to_datetime(df['date'])
        rows = len(df)

        train_idx = int(train/100 * rows)
        eval_size = int((eval)/100 * rows)
        eval_idx = train_idx + eval_size
        
        train_df = df[: train_idx]
        eval_df = df[train_idx:eval_idx]
        test_df = df[eval_idx:]

        # Only the months in 'testing_months'
        test_df = test_df.loc[test_df['date'].dt.month.isin(testing_months)]

        return train_df, eval_df, test_df

    def normalise(self, df: pd.DataFrame):
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].astype(float)
        
        numeric_df = df.loc[:, numeric_cols]
        normalized_df = (numeric_df - numeric_df.min()) / (numeric_df.max() - numeric_df.min())

        df.loc[:, numeric_cols] = normalized_df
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
        
    def add_is_working_day_column(self,df: pd.DataFrame, country_code:str = 'NL'):
    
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
    
    def add_lagging_weighted_average(self,df: pd. DataFrame, feature_columns: list, years: int = 3, weight_decay:int = 0.9, train:bool = False) -> pd.DataFrame:
        """
        Adds lagging weighted average for the specified features over the same date in previous years.
        """
        df = df.copy()
        df.index = df['date']
        df['date'] = pd.to_datetime(df['date'])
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
                    elif not train:
                        if past_date in self._raw['date']:
                            weight = weight_decay ** year_offset
                            weighted_sum += self._raw.loc[past_date, feature] * weight
                            total_weight += weight


                        
                if total_weight > 0:
                    weighted_avg.iloc[i] = weighted_sum / total_weight
                else:
                    weighted_avg.iloc[i] = df.loc[current_date, feature]

            lagging_features[f'{feature}_lagging_avg_{years}y'] = weighted_avg

        df_with_lagging_avg = pd.concat([df, lagging_features], axis=1)
        
        return df_with_lagging_avg
    
    def add_lagging_features(self, df: pd.DataFrame, feature_columns: list, lags: list=None) -> pd.DataFrame:
        """
        Adds lagging features to the dataset.
        
        Args:
        - df (pd.DataFrame): The input dataframe.
        - feature_columns (list): The list of columns to add lagging features for.
        - lags (list): The list of lag values to add.
        
        Returns:
        - df_with_lags (pd.DataFrame): The dataframe with lagging features added.
        """
        df_with_lags = df.copy()
        if lags == None:
            lags = [1, 2, 3]
        
        for feature in feature_columns:
            for lag in lags:
                lagged_feature = Lag(lag).fit_transform(df[feature])
                df_with_lags[f'{feature}_lag_{lag}days'] = lagged_feature
                if df_with_lags[f'{feature}_lag_{lag}days'].isnull().all():
                    df_with_lags[f'{feature}_lag_{lag}days'] = df[feature]
        
        return df_with_lags
    
    def add_lagged_average(self, df: pd.DataFrame, feature_columns: list, lags: list=None) -> pd.DataFrame:
        """
        Returns average of the lagged features for the specified columns.

        Args:
            df (pd.DataFrame): _description_
            feature_columns (list): _description_
            lags (list): _description_

        Returns:
            pd.DataFrame: _description_
        """
        
        lag_transformer = Lag(lags)
        df_copy = df.copy()
        if lags == None:
            lags = [365, 730, 1095]

        for feature in feature_columns:
            df_lagged = lag_transformer.fit_transform(df_copy[feature])
            #if lag is not available, replace with the mean of the column
            for datapoint in df_lagged:
                if pd.isnull(datapoint).all():
                    df_lagged = df_lagged.fillna(df_lagged.mean())

            df_lagged.columns = ['lag_1_year_{feature}', 'lag_2_years_{feature}', 'lag_3_years_{feature}']

            weights = [0.5, 0.3, 0.2]

            df_lagged['weighted_average'] = (df_lagged['lag_1_year_{feature}'] * weights[0] +
                                    df_lagged['lag_2_years_{feature}'] * weights[1] +
                                    df_lagged['lag_3_years_{feature}'] * weights[2])
            df = pd.concat([df, df_lagged], axis=1)
            
        return df


    def remove_outliers_zscore(self, data: pd.DataFrame, threshold: int = 3):
        
        ignore_columns = ['date']
        numerical_columns = data.drop(columns=ignore_columns).select_dtypes(include=[np.number]).columns
        
        # Calculate Z-scores for the significant features
        z_scores = np.abs(stats.zscore(data[numerical_columns], nan_policy='omit'))
        outlier_mask = z_scores > threshold
        outlier_counts = np.sum(outlier_mask, axis=1)
        
        # Keep rows with no more than one outlier in significant features
        cleaned_data = data[outlier_counts != 1]
        
        # Print the number of removed rows 
        removed_rows = len(data) - len(cleaned_data)
        print(f"Removed {removed_rows} rows with singular outlier.")
        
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
        """
        ## ADDED FOR TRAIN and EVAL ###
        # for all features look up in old raw data table
        if df.rolling(window=window) in self._raw['date'].index:
            rolling_df = self._raw[columns_to_include].rolling(window=window, min_periods=1).mean(numeric_only=True) # making sure NaN vales are not included
        else:
            rolling_df = df[columns_to_include].rolling(window=window, min_periods=1).mean(numeric_only=True)
            
        ###### Up until here ####
        """
        rolling_df = df[columns_to_include].rolling(window=window, min_periods=1).mean(numeric_only=True)
        rolling_df = rolling_df.add_suffix(f'_rolling_avg_{window}d')
        df_with_rolling_avg = pd.concat([df, rolling_df], axis=1)
        
        return df_with_rolling_avg

    def add_season(self, df: pd.DataFrame):
        df['date'] = pd.to_datetime(df['date'])
        df['season'] = df['date'].dt.month.apply(self._get_season)
        df = pd.get_dummies(df, columns=['season'], prefix='is')
        return df
    
    def feature_engineering_pipeline(self, df: pd.DataFrame, train:bool=False):
        # df = pd.read_csv('../data/processed/merged/merged_first.csv')
        target_columns = ['NO2', 'O3']
        print(f"Before feature_engineering_pipeline: {len(df)}")
        
        # Remove features that are too coorelated or not relevant
        df.columns = df.columns.str.strip()
        df.drop(['timestamp_measured', 'YYYYMMDD', '# STN', 'benzeen','PM25','FHVEC', 'FG', 'DR', 'NG', 'FHX', 'FHXH', 'FHN', 'FHNH', 'FXX', 'FXXH', 'TN', 'TNH', 'TX', 'TXH', 'T10N', 'SQ', 'RHX', 'RHXH', 'PX', 'PXH', 'PN', 'PNH', 'VVNH', 'VVXH', 'UX', 'UXH', 'UN', 'UNH', 'EV24'], axis=1, inplace=True)
        
        #lagging average
        df = self.add_lagging_weighted_average(df, target_columns, years=3, weight_decay=0.9, train=train)
        print(f"After lagging_average: {len(df)}")
        
        # add rolling averages
        df = self.add_rolling_average(df, window=7, exclude_columns=['is_working_day', 'is_Winter', 'is_Spring', 'is_Summer', 'is_Autumn', 'NO2_lagging_avg_3y', 'O3_lagging_avg_3y'])
        print(f"After rolling_average: {len(df)}")
        
        # Remove outliers
        df = self.remove_outliers_zscore(df, threshold=3)
        print(f"After remove_outliers_zscore: {len(df)}")
        df = self.normalise(df)
        print(f"After standardize: {len(df)}")

        #getting the season
        df = self.add_season(df)
        print(f"After add_season: {len(df)}")

        # adding holiday
        df = self.add_is_working_day_column(df)

        # design dataset with only relevant columns (without date, timestampt, YYYYMMDD,# stn)
        df = df.drop(['date'], axis=1)

        # Convert categorical columns to one-hot encoding
        bool_cols = df.select_dtypes(include=['bool']).columns
        df[bool_cols] = df[bool_cols].astype(int)
        
        return df
    
    def create_labels(self, df, no2_col='NO2', o3_col='O3', shape='3d'):
        """
        Create labels for predicting pollution levels in the next three days.
        
        Args:
        - df (pd.DataFrame): The input dataframe containing pollution data.
        - no2_col (str): The name of the NO2 column.
        - o3_col (str): The name of the O3 column.
        
        Returns:
        - labels (np.array): An array where each row contains three tuples: 
                            [(NO2_day1, O3_day1), (NO2_day2, O3_day2), (NO2_day3, O3_day3)].
        """
        labels = []

        # Iterate over the data points
        for i in range(len(df) - 3):  # Can't get the labels for last three days
            label = [
                (df[no2_col].iloc[i + 1], df[o3_col].iloc[i + 1]),
                (df[no2_col].iloc[i + 2], df[o3_col].iloc[i + 2]),
                (df[no2_col].iloc[i + 3], df[o3_col].iloc[i + 3])
            ]
            labels.append(label)
        
        labels = np.array(labels)
        truncated_df = df.iloc[:-3, :]
        
        if shape == 'flat':
            labels = labels.reshape(labels.shape[0], -1)
        
        return truncated_df, labels
    
    def apply_log_transform(self, data:np.array):
        data = data.abs()+1
        return np.log1p(data)
    
    def create_labels1(self, df: pd.DataFrame, label: str ='NO2', to_df: bool = True )-> tuple:
        """
        Create labels for predicting pollution levels in the next three days.
        
        Args:
        - df (pd.DataFrame): The input dataframe containing pollution data.
        - no2_col (str): The name of the NO2 column.
        - o3_col (str): The name of the O3 column.
        
        Returns:
        - labels (np.array): An array where each row contains three tuples: 
                            [(NO2_day1, O3_day1), (NO2_day2, O3_day2), (NO2_day3, O3_day3)].
        """
        if label == 'NO2':
            col_drop = 'O3'
        else:
            col_drop = 'NO2'

        df = df.drop([col_drop], axis = 1, inplace=True)
        labels = []

        # Iterate over the data points
        for i in range(len(df) - 3):  # Can't get the labels for last three days
            label = [ df[label].iloc[i + 1], 
                     df[label].iloc[i + 2], 
                     df[label].iloc[i + 3]
                    ]
            labels.append(label)
        
        labels = np.array(labels)
        labels_df = pd.DataFrame(labels, columns=['Day_1', 'Day_2', 'Day_3'])
        truncated_df = df.iloc[:-3, :]
        if to_df:
            return truncated_df, labels_df
        else:
            return truncated_df, labels