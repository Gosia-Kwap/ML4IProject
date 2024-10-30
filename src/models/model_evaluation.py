
import math
import numpy as np
from sklearn.metrics import mean_squared_error
import tensorflow as tf
import matplotlib.pyplot as plt
import os
import sys
root = os.getcwd()
print(root)
sys.path.append(os.path.abspath(os.path.join(root, 'src' )))
from features.data_visualisation import Plotter


class Evaluator:
    def __init__(self):
        pass
    def _print_mse(self, trainY, testY, train_predict, test_predict):
        """
        Prints the root mean squared error (RMSE) of the model predictions 
        for the training and test datasets.
        
        Parameters:
        trainY (numpy array): The true labels of the training data.
        testY (numpy array): The true labels of the test data.
        train_predict (numpy array): The predicted labels of the training data.
        test_predict (numpy array): The predicted labels of the test data.
        """
        trainY_flat = trainY.reshape(-1, trainY.shape[-1])
        train_predict_flat = train_predict.reshape(-1, train_predict.shape[-1])
        
        testY_flat = testY.reshape(-1, testY.shape[-1])
        test_predict_flat = test_predict.reshape(-1, test_predict.shape[-1])
        
        train_rmse = math.sqrt(mean_squared_error(trainY_flat, train_predict_flat))
        test_rmse = math.sqrt(mean_squared_error(testY_flat, test_predict_flat))

        print('Train RMSE: %.3f RMSE' % (train_rmse))
        print('Test RMSE: %.3f RMSE' % (test_rmse)) 
    

    def _r2_metric(self, y_true, y_pred):
        
        """
        Computes the R2 score of the model predictions, given the true labels and the predicted labels.
        
        Parameters:
        y_true (numpy array): The true labels of the data.
        y_pred (numpy array): The predicted labels of the data.
        
        Returns:
        float: The R2 score of the model predictions.
        """
        ss_res = tf.reduce_sum(tf.square(y_true - y_pred))
        ss_tot = tf.reduce_sum(tf.square(y_true - tf.reduce_mean(y_true)))
        return 1 - ss_res / (ss_tot + tf.keras.backend.epsilon())

    def plot_loss(self, history):
        """
        Plots the training and validation loss over epochs from the model's history.

        Parameters:
        history : History object
            The history object returned by the `fit` method of a Keras model, containing
            the loss values for each epoch during training and validation.

        Returns:
        None
        """
        plt.figure(figsize=(10, 5))
        plt.plot(history.history['loss'], label='Training Loss')
        plt.plot(history.history['val_loss'], label='Validation Loss')
        plt.title('Model Loss')
        plt.ylabel('Loss')
        plt.xlabel('Epoch')
        plt.legend()
        plt.grid(True)
        plt.show()

    def evaluate(self, model, x_train, y_train, x_test, y_test, feature):
        """
        Evaluates the given model on the given data and plots the predictions vs the true values.

        Parameters:
        model : Keras model
            The model to evaluate.
        x_train : numpy array
            The training data.
        y_train : numpy array
            The training labels.
        x_test : numpy array
            The test data.
        y_test : numpy array
            The test labels.
        feature : str
            The name of the feature that is being predicted.

        Returns:
        None
        """
        plot = Plotter()
        y_train_pred = model.predict(x_train)
        y_test_pred = model.predict(x_test)
        self._print_mse(y_train, y_test, y_train_pred, y_test_pred)
        r2 = self._r2_metric(y_test, y_test_pred)
        print(f'R2: {r2}')
        test_loss = model.evaluate(x_test, y_test)
        print(f"Test Loss: {test_loss}")
        shape = y_test_pred.shape
        for i in range(3):
            y_test_pred = y_test_pred.reshape(shape[0], shape[2])
            y_test = y_test.reshape(shape[0], shape[2])
            plot.plot_pred_vs_true(y_test_pred[:,i], y_test[:, i], feature)
        
