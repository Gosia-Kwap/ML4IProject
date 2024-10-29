from uploading_metric import GenerateMetrics
import os

root = os.getcwd()
scaler_path=os.path.join(root, 'models', 'scaler')
m = GenerateMetrics(scaler_path, root, 'NO2')
m.generate_metric('NO2')