import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


class NN():
    def __init__(self):
        pass

    def fnn(self, optimizer:str = 'adam', units: int = 32, shape: tuple = (None, 8)):
        model = keras.Sequential([
                layers.Input(shape=shape),
                layers.Dense(units, activation='relu'),
                layers.Dense(16, activation='relu'),
                layers.Dense(2),
        ])
        model.compile(loss='mean_squared_error', optimizer=optimizer)
        return model
    
    def rnn(self, h_units: int = 10, input_shape: tuple = (None, 8)):
        model = keras.Sequential([
                layers.SimpleRNN(units=h_units,input_shape=input_shape,activation='tanh',),
                layers.Dense(2,activation='linear'),
        ])
        model.compile(loss='mean_squared_error', optimizer='adam', 
              metrics=[keras.metrics.RootMeanSquaredError()])
        return model
    
    def lstm(self, h_units: int = 8, input_shape: tuple = (None, 8)):
        model = tf.keras.Sequential([
                layers.LSTM(units = h_units, activation='relu', input_shape=input_shape),
                layers.Dense(2, activation = 'linear')
            ])
        model.compile(loss='mean_squared_error', optimizer='adam', 
                    metrics=[keras.metrics.RootMeanSquaredError()])
        return model