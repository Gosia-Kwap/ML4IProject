# Monitoring and Forecasting Air Pollution in Utrecht using Machine Learning

This is the repository for air pollution forecasting for the Machine Learning for Industry course. 
For now, this repository only includes the data collection and data preprocessing part of the project.
In the future, model training, evaluation, deployment, the results, and the conclusion of the project can be found here. 

Using API's, the data has been collected from two governmental websites (RIVM and KNMI). This data was merged into one dataset to do feature engineering. 
Some additional features were created and the correlation between the final features was inspected, resulting in the removal of highly correlated features. 
Lagging features and rolling average features were added for more accurate prediction
Standardization was applied to the data to ensure fixed ranges of the data. 

## Instructions:

In the loading_pipeline weather stations that measure the pollutants and the weather can be adjusted. For now, these are set to measure the data for Utrecht. The period for which the model will be trained on can be adjusted too. The train, evaluation, and test set split as default is set to 70%, 20%, 10%. 

The preprocessing pipeline uses the merged dataset that was fetched in the loading_pipeline. In the preprocessing pipeline, the months that the model will be tested on are set to be December, April, July, and October. These can be adjusted when needed. 

The preprocessing pipeline handles O3 and NO2 data separately, resulting in 6 separate .csv files that contain the train, validation, and test set of NO2 and O3. These files are used to train, validate and test the models. 

The models can be run from the notebooks, located in the \notebooks folder. They implement functions that are defined in files in the \models folder and use the preprocessed data that are saved in .csv files in the \data\processed folder. The notebooks containing the models are separated for the target features O3 and NO2. 
