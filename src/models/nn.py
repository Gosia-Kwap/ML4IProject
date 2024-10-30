import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from keras import regularizers
from keras import optimizers

class NN:
    def __init__(self):
        pass


    def rnn(self, h_units: int = 32, input_shape: tuple = (None, 35), output_timesteps: int = 3, lr_reg = 0.002, loss = 'mse', lr_opt = 0.001):
        """
        Builds a simple RNN model with two SimpleRNN layers and a Dense layer at the end.

        Parameters
        ----------
        h_units : int, optional
            The number of hidden units in each SimpleRNN layer. Defaults to 32.
        input_shape : tuple, optional
            The shape of the input data. Defaults to (None, 35).
        output_timesteps : int, optional
            The number of timesteps to predict. Defaults to 3.
        lr_reg : float, optional
            The L2 regularization factor for the first SimpleRNN layer. Defaults to 0.002.
        loss : str, optional
            The loss function to use. Defaults to 'mse'.
        lr_opt : float, optional
            The learning rate for the Adam optimizer. Defaults to 0.001.

        Returns
        -------
        model : tf.keras.Model
            The RNN model.
        """
        model = keras.Sequential([
                layers.SimpleRNN(units=h_units,input_shape=input_shape,activation='relu', return_sequences=True, kernel_regularizer= regularizers.l2(lr_reg)),

                layers.SimpleRNN(units=h_units,input_shape=input_shape,activation='sigmoid', return_sequences=True),
    
                layers.Dense(output_timesteps, activation='sigmoid')
        ])
        model.compile(loss=loss, optimizer=optimizers.Adam(learning_rate=lr_opt))
        return model
    
    def lstm(self, h_units: int = 64, input_shape: tuple = (None, 35), n_steps_out: int = 3, lr_opt = 0.001, loss = 'mse'):

        """
        Builds a simple LSTM model with two layers and a dense layer at the end.
        
        Parameters
        ----------
        h_units : int, optional
            The number of hidden units in each LSTM layer. Defaults to 64.
        input_shape : tuple, optional
            The shape of the input data. Defaults to (None, 35).
        n_steps_out : int, optional
            The number of timesteps to predict. Defaults to 3.
        lr_opt : float, optional
            The learning rate for the Adam optimizer. Defaults to 0.001.
        loss : str, optional
            The loss function to use. Defaults to 'mse'.
        
        Returns
        -------
        model : tf.keras.Model
            The LSTM model.
        """
        model = tf.keras.Sequential([
            layers.LSTM(units=h_units,input_shape=input_shape,activation='relu', return_sequences=True),
            layers.LSTM(units=h_units,input_shape=input_shape,activation='relu', return_sequences=True),
            layers.Dense(n_steps_out, activation='sigmoid')
        ])
      
        model.compile(loss=loss , optimizer=optimizers.Adam(lr_opt))  
        return model
    