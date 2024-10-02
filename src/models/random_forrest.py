import sys
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import pandas as pd

file_path = os.path.join(os.getcwd(), 'data', 'processed', 'processed_train.csv')
train = pd.read_csv(file_path)
print(train.head())
