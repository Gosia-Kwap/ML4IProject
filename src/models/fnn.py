import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

class Models():
    def __init__(self):
        pass
    
    def fnn(self):
        model = keras.Sequential([
            layers.input(shape=(1,)) #this is probs more than 1
            layers.Dense(32, activation='relu'),
            layers.Dense(1)
            ])

        model.compile(optimizer='adam', loss='mean_squared_error')
        return model