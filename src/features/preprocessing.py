import pandas as pd
import holidays
import numpy as np
from scipy import stats
from sktime.transformations.series.lag import Lag
from sklearn.decomposition import PCA
from sklearn.preprocessing import MinMaxScaler as MinM
import os
import pickle

def ensure_dir_exists(file_path: str):
    """Ensures the directory exists for the given file path."""
    dir_name = os.path.dirname(file_path)
    if not os.path.exists(dir_name):
        os.makedirs(dir_name)


class Preprocessing():
    def __init__(self, feature_name:str, pca_model_file: str = 'models/pca_model', scaler_file: str = 'models/scaler'):
        """
        Constructor for Preprocessing class.
        
        Loads the raw data from 'data/raw/merged.csv' and stores it
        in the class attribute _raw. The columns are stripped of
        leading and trailing whitespace.
        """
        
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        raw_data = os.path.join(root, 'data', 'raw', 'merged.csv')
        self._raw = pd.read_csv(raw_data)
        self._raw.columns = self._raw.columns.str.strip()
        self.pca_model_file = f'{pca_model_file}_{feature_name}.pkl'
        self.scaler_file = f'{scaler_file}_{feature_name}.pkl'
        self.feature = feature_name

    def split(self, df:pd.DataFrame, train: int = 70, eval: int = 20, test: int = 10)-> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Splits a given DataFrame into three parts: train, eval, and test.
        
        The train, eval, and test sizes are given as percentages of the total DataFrame size.
        
        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to split.
        train : int, default = 70
            The percentage of the total DataFrame size for the training set.
        eval : int, default = 20
            The percentage of the total DataFrame size for the evaluation set.
        test : int, default = 10
            The percentage of the total DataFrame size for the test set.
        
        Returns
        -------
        train_df : pd.DataFrame
            The training DataFrame.
        eval_df : pd.DataFrame
            The evaluation DataFrame.
        test_df : pd.DataFrame
            The test DataFrame.
        """
        try:
            train + eval + test == 100
        except:
            raise ValueError("The train, eval and test percentages don't add up to 100")
        
        rows = len(df)

        train_idx = int(train/100 * rows)
        eval_size = int((eval)/100 * rows)
        eval_idx = train_idx + eval_size
        
        train_df = df.iloc[: train_idx]
        eval_df = df.iloc[train_idx:eval_idx]
        test_df = df.iloc[eval_idx:]
        
        print(f"train: {len(train_df)}, eval: {len(eval_df)}, test: {len(test_df)}")

        return train_df, eval_df, test_df

    def normalise(self, df: pd.DataFrame, train: bool = False) -> pd.DataFrame:
        """
        Normalizes all numeric columns of a given DataFrame to values between 0 and 1.
        
        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to normalize.
        train : bool
            Whether to train the scaler and save it, or load and apply the existing scaler.
        
        Returns
        -------
        pd.DataFrame
            The normalized DataFrame.
        """
        
        # Select numeric columns and convert to float
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].astype(float)
        numeric_df = df.loc[:, numeric_cols]
        
        if train:
            ensure_dir_exists(self.scaler_file)
            
            # Fit and save the scaler
            scaler = MinM()
            normalized_array = scaler.fit_transform(numeric_df)
            pickle.dump(scaler, open(self.scaler_file, 'wb'))
        else:
            # Load the scaler and transform the data
            if os.path.exists(self.scaler_file):
                scaler = pickle.load(open(self.scaler_file, 'rb'))
                normalized_array = scaler.transform(numeric_df)
            else:
                raise FileNotFoundError(f"Scaler model file '{self.scaler_file}' not found. Please train the model first.")
        
        normalized_df = pd.DataFrame(normalized_array, columns=numeric_cols, index=df.index)
        
        df.update(normalized_df)
        return df
    
    def _get_season(self,month: int) -> str:
        """
        Determine the season of the given month.

        Parameters
        ----------
        month : int
            The month as an integer (1-12).

        Returns
        -------
        str
            The season as a string ('Winter', 'Spring', 'Summer', 'Autumn').
        """
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Autumn'
        
    def add_is_working_day_column(self,df: pd.DataFrame, country_code:str = 'NL') -> pd.DataFrame:
        """
        Adds a column 'is_working_day' to the given DataFrame

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to add the column to.
        country_code : str, optional
            The country code to use for public holidays (Default is 'NL').

        Returns
        -------
        pd.DataFrame
            The DataFrame with the 'is_working_day' column added.
        """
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
    
    def add_lagging_features(self, df: pd.DataFrame, lags: list=None) -> pd.DataFrame:
       
        """
        Adds lagging features to the given DataFrame.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to add the lagging features to.
        lags : list, default = [1, 2, 3]
            The lags to use for the lagging features.

        Returns
        -------
        pd.DataFrame
            The DataFrame with the lagging features added.
        """
        
        
        df_with_lags = df.copy()
        df_with_lags.index = pd.to_datetime(df_with_lags['date'])
        df_with_lags = df_with_lags.asfreq('D', method='pad')
        if lags == None:
            lags = [1, 2, 3]
        lagger = Lag(lags, index_out='original')
        lagged_feature = lagger.fit_transform(df[self.feature])
        for i in range(len(lags)):
            df_with_lags[f'{self.feature}_lag_{lags[i]}days'] = lagged_feature.iloc[:,i]
            df_with_lags[f'{self.feature}_lag_{lags[i]}days'].fillna(df[self.feature], inplace=True)
        
        return df_with_lags
    
    def add_lagged_average(self, df: pd.DataFrame, lags=None) -> pd.DataFrame:
        """
        Adds a column with the weighted average of the specified feature over the given lags.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to add the column to.
        lags : list, default = None
            The lags to use for the weighted average.

        Returns
        -------
        pd.DataFrame
            The DataFrame with the column added.
        """
        if lags == None:
            lags = [365, 730, 1095]
        lag_transformer = Lag(lags=lags, index_out='original')
        df_copy = df.copy()

        df_lagged = lag_transformer.fit_transform(df_copy[self.feature])

        
        # When the lag is NaN, fill it with the original value
        for i in range(len(lags)):
            df_lagged.iloc[:, i].fillna(df_copy[self.feature], inplace=True)

        df_lagged.columns = [f'lag_1_year_{self.feature}', f'lag_2_years_{self.feature}', f'lag_3_years_{self.feature}']
        weights = [0.5, 0.3, 0.2]

        df_lagged[f'weighted_average_{self.feature}'] = (df_lagged[f'lag_1_year_{self.feature}'] * weights[0] +
                                df_lagged[f'lag_2_years_{self.feature}'] * weights[1] +
                                df_lagged[f'lag_3_years_{self.feature}'] * weights[2])
        df = pd.concat([df, df_lagged[f'weighted_average_{self.feature}']], axis=1) 
        return df

    def remove_outliers_with_extreme_event_detection(self, data: pd.DataFrame, threshold: int = 3, window_size: int = 3) -> pd.DataFrame:
        
        """
        Removes outliers from the given DataFrame.

        Parameters
        ----------
        data : pd.DataFrame
            The DataFrame to remove outliers from.
        threshold : int, default = 3
            The Z-score threshold above which a value is considered an outlier.
        window_size : int, default = 3
            The number of consecutive days to check for an extreme weather event.

        Returns
        -------
        pd.DataFrame
            The DataFrame with the outliers removed.
        """
        ignore_columns = ['date']
        numerical_columns = data.drop(columns=ignore_columns).select_dtypes(include=[np.number]).columns
        
        # Calculate Z-scores for the numerical columns
        z_scores = np.abs(stats.zscore(data[numerical_columns], nan_policy='omit'))
        outlier_mask = z_scores > threshold
        outlier_mask = pd.DataFrame(outlier_mask, columns=numerical_columns)
        outlier_mask.reset_index()
        print(f"Found {np.sum(outlier_mask.values)} outliers.")

        # Identify rows with multiple outliers
        outlier_counts = np.sum(outlier_mask, axis=1)

        # Set a condition for consecutive days with multiple outliers
        extreme_event_rows = []
        for i in range(len(outlier_counts) - window_size + 1):
            # Check if the sum of outliers across the window exceeds a threshold
            window_outliers = outlier_counts[i:i + window_size]
            if np.all(window_outliers >= 2):
                extreme_event_rows.extend(range(i, i + window_size))
        
        # Remove duplicates
        extreme_event_rows = sorted(set(extreme_event_rows))
        
        # Replace singular outliers with the previous day's value, but ignore extreme event rows
        singular_outlier_rows = np.where((outlier_counts >= 1) & (outlier_counts <= 2))[0]
        for idx in singular_outlier_rows:
            if idx in extreme_event_rows:
                continue
            for col_idx in (numerical_columns):
                if outlier_mask.loc[outlier_mask.index[idx], col_idx]:
                    if idx > 0:  
                        data.loc[data.index[idx], col_idx] = data.loc[data.index[idx - 1], col_idx]
    
        
        replaced_values = len(singular_outlier_rows) - len([r for r in singular_outlier_rows if r in extreme_event_rows])
        print(f"Replaced {replaced_values} singular outlier values with the previous day's value.")
        print(f"Skipped {len(extreme_event_rows)} rows identified as part of extreme weather events.")
        
        return data

    def uncorrelated_features(self, df: pd.DataFrame, target_columns: list) -> pd.DataFrame:
        """
        Finds the uncorrelated features for the given target columns.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to find the uncorrelated features for.
        target_columns : list
            The columns to find the uncorrelated features for.

        Returns
        -------
        list
            A list of the uncorrelated features.
        """
        top_features = []
        for target in target_columns:   
            correlations = df.corr()[target].abs()
            correlated_features = correlations[correlations > 0.5].index
            top_features.extend(correlated_features)

        return list(set(top_features))

    def add_rolling_average(self, df:pd.DataFrame, window: int=7, exclude_columns: list = None) -> pd.DataFrame:
        """
        Adds a rolling average column to the given DataFrame.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to add the column to.
        window : int, default = 7
            The size of the rolling window.
        exclude_columns : list, default = None
        if exclude_columns is None:
            exclude_columns = []
        Returns
        -------
        pd.DataFrame
            The DataFrame with the rolling average column added.
        """
        if exclude_columns is None:
            columns_to_include = df.columns
        else:
            columns_to_include = [col for col in df.columns if col not in exclude_columns]
        
        rolling_df = df[columns_to_include].rolling(window=window, min_periods=1).mean(numeric_only=True)
        rolling_df = rolling_df.add_suffix(f'_rolling_avg_{window}d')
        df_with_rolling_avg = pd.concat([df, rolling_df], axis=1)
        
        return df_with_rolling_avg

    def add_season(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adds a column 'season' to the given DataFrame.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to add the column to.

        Returns
        -------
        pd.DataFrame
            The DataFrame with the 'is_season' column added.
        """
        df['date'] = pd.to_datetime(df['date'])
        df['season'] = df['date'].dt.month.apply(self._get_season)
        df = pd.get_dummies(df, columns=['season'], prefix='is')
        return df
    
    def handle_nan(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Replaces NaNs in the given DataFrame with the previous day's value and drops rows with remaining NaNs.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to handle NaNs in.

        Returns
        -------
        pd.DataFrame
            The DataFrame with NaNs replaced and rows with remaining NaNs dropped.
        """
        # Replace NaNs with the previous day's value
        df.fillna(method='ffill', inplace=True)
    
        # Drop rows where any value is still NaN (meaning the previous value was also NaN)
        df.dropna(inplace=True)

        return df
    
    def perform_pca(self, df: pd.DataFrame, n_components: int = 14, train: bool = True) -> pd.DataFrame:
        """
        Applies Principal Component Analysis to the given DataFrame, separating features from the target variable.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to apply PCA to.
        target : str
            The target variable to separate from the features.
        n_components : int, default = 14
            The number of components to retain from the PCA transformation.
        train : bool, default = True
            Indicates whether the data is for training or not.

        Returns
        -------
        pd.DataFrame
            A DataFrame with the PCA results, including the target variable.
        """
        target = self.feature
        X = df.drop(columns=[target])
        y = df[target]
        
        if train:
            ensure_dir_exists(self.pca_model_file)
            
            # Apply PCA and save the model
            pca = PCA(n_components=n_components)
            X_pca = pca.fit_transform(X)
            with open(self.pca_model_file, 'wb') as f:
                pickle.dump(pca, f)
        else:
            # Load the PCA model and apply the transformation
            if os.path.exists(self.pca_model_file):
                with open(self.pca_model_file, 'rb') as f:
                    pca = pickle.load(f)
                X_pca = pca.transform(X)
            else:
                raise FileNotFoundError(f"PCA model file '{self.pca_model_file}' not found. Please train the model first.")

        # Create a DataFrame with PCA results
        df_pca = pd.DataFrame(X_pca, columns=[f'PC{i+1}' for i in range(n_components)])

        # Add the target variable back to the PCA DataFrame
        df_pca[target] = y.reset_index(drop=True)  # Reset index to align with PCA DataFrame

        return df_pca
        
    def apply_log_transform(self, data:np.array) -> np.array:
        """
        Applies a log transformation to the given array.

        Parameters
        ----------
        data : np.array
            The array to transform.

        Returns
        -------
        np.array
            The transformed array.
        """
        
        data = data.abs()+1
        return np.log1p(data)

    def create_labels(self, df: pd.DataFrame, target: str ='NO2', to_df: bool = True )-> tuple:      
        """
        Create labels for predicting pollution levels in the next three days.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to create labels for.
        target : str, default = 'NO2'
            The target variable to use for creating the labels.
        to_df : bool, default = True
            Whether to return the labels as a DataFrame or as a numpy array.

        Returns
        -------
        tuple
            A tuple containing the truncated DataFrame and the labels, either as a DataFrame or a numpy array with the following structure: [label_day1, label_day2, label_day3)].
        """ 
        labels = []
        df.set_index('date', inplace=True)
        
        # Iterate over the data points
        for i in range(len(df) - 3):  # Can't get the labels for last three days
            label = [ df[target].iloc[i + 1], 
                     df[target].iloc[i + 2], 
                     df[target].iloc[i + 3]
                    ]
            labels.append(label)
        
        labels = np.array(labels)
        labels_df = pd.DataFrame(labels, columns=['Day_1', 'Day_2', 'Day_3'])
        truncated_df = df.iloc[:-3, :]
        if to_df:
            return truncated_df, labels_df
        else:
            return truncated_df, labels   
    
    def feature_engineering_pipeline(self, df: pd.DataFrame, train:bool=False) -> pd.DataFrame:
        """
        A pipeline for feature engineering for the given DataFrame and feature.

        This pipeline does the following:
        1. Drop columns that are not needed
        2. Remove outliers
        3. Drop features that are too correlated or not relevant
        4. Handle missing values
        5. Add rolling averages
        6. Add lagging features
        7. Add lagged averages
        8. Normalise the data
        9. Add season
        10. Add holiday
        11. Drop the 'date' column
        12. Convert categorical columns to one-hot encoding
        13. Perform a PCA on the features

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to apply the pipeline to.
        feature : str
            The feature to use in the pipeline.
        train : bool, default = False
            Whether this is the training DataFrame.

        Returns
        -------
        pd.DataFrame
            The DataFrame after applying the pipeline.
        """
        target_columns = ['NO2', 'O3']
        print(f"Before feature_engineering_pipeline: {len(df)}")
        df.index = pd.to_datetime(df['date'])
        
        # Drop columns that are not needed
        df = df.drop(['timestamp_measured', 'YYYYMMDD', '# STN', 'benzeen'], axis=1)
        
        # Remove outliers
        df = self.remove_outliers_with_extreme_event_detection(df, threshold=3)
        print(f"After removing the outliers: {len(df)}")

        # Remove features that are too coorelated or not relevant
        df.columns = df.columns.str.strip()
        df = df.drop( ['PM25','FHVEC', 'FG', 'DR', 'NG', 'FHX', 'FHXH', 'FHN', 'FHNH', 'FXX', 'FXXH', 'TG', 'TNH', 'TXH', 'T10N', 'SQ', 'RHX', 'RHXH', 'PX', 'PXH', 'PN', 'PNH', 'VVNH', 'VVXH', 'UX', 'UXH', 'UN', 'UNH', 'DDVEC', 'TXH', 'T10NH', 'EV24', 'Q'], axis=1)
        if self.feature == 'NO2':
            df = df.drop(['TX', 'SP'], axis=1)
        elif self.feature == 'O3':
            df = df.drop([ 'TN', 'RH', 'PG'], axis=1)
            
        # Handling missing values
        # performed at this stage so rows are not dropped based on missing values in feature we will drop later
        df = self.handle_nan(df)
        
        # add rolling averages
        df = self.add_rolling_average(df, window=7, exclude_columns=['is_working_day', 'is_Winter', 'is_Spring', 'is_Summer', 'is_Autumn'])
        print(f"After rolling_average: {len(df)}")
        
        # Add lagging features
        df = self.add_lagging_features(df, lags=[1, 2, 3])
        
        # Add lagged average
        df = self.add_lagged_average(df, lags=[365, 730, 1095]) 
        
        df = self.normalise(df, train)
        print(f"After standardize: {len(df)}")

        #getting the season
        df = self.add_season(df)
        print(f"After add_season: {len(df)}")

        # adding holiday
        df = self.add_is_working_day_column(df)

        # Drop the 'date' column
        df.index = pd.to_datetime(df['date'])
        df = df.drop(['date'], axis=1)

        # Convert categorical columns to one-hot encoding
        bool_cols = df.select_dtypes(include=['bool']).columns
        df[bool_cols] = df[bool_cols].astype(int)
        
        df_for_pca = df.copy()
        
        # Perform a PCA on the features
        df_for_pca = self.perform_pca(df_for_pca, n_components=14, train=train)
        print(f"After PCA: {len(df)}")
        df_for_pca.index = df.index
        
        return df_for_pca
    
    def reverse_pca(self, data) -> pd.DataFrame:
        """
        Reverse the PCA transformation on the given data.

        Parameters:
        data : pd.DataFrame
            The data to reverse the PCA transformation on.
        
        Returns:
        pd.DataFrame
            The data after reversing the PCA transformation.
        """
        
        if os.path.exists(self.pca_model_file):
            with open(self.pca_model_file, 'rb') as f:
                pca = pickle.load(f)
            data = pca.inverse_transform(data)
        else:
            raise FileNotFoundError(f"PCA model file '{self.pca_model_file}' not found. Please train the model first.")
        
        return data
    
    def reverse_normalise(self, data) -> pd.DataFrame:
        """
        Reverse the MinMaxScaler transformation on the given data.

        Parameters:
        data : pd.DataFrame
            The data to reverse the MinMaxScaler transformation on.
        
        Returns:
        pd.DataFrame
            The data after reversing the MinMaxScaler transformation.
        """
        
        if os.path.exists(self.scaler_file):
            with open(self.scaler_file, 'rb') as f:
                scaler = pickle.load(f)
            data = scaler.inverse_transform(data)
        else:
            raise FileNotFoundError(f"Scaler model file '{self.scaler_file}' not found. Please train the model first.")
        
        return data
    
