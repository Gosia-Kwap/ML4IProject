# Monitoring and Forecasting Air Pollution in Utrecht using Machine Learning

This is the repository for air pollution forecasting for the Machine Learning for Industry course. 

Using API's, the data has been collected from two governmental websites (RIVM and KNMI). This data was merged into one dataset to do feature engineering. 
Some additional features were created and the correlation between the final features was inspected, resulting in the removal of highly correlated features. 
Lagging features and rolling average features were added for more accurate prediction
Standardization was applied to the data to ensure fixed ranges of the data. 

Several separate models were developed to predict the pollution levels of NO2 and O3.

## Instructions:

Here's how you can start using our app!

### Local Setup

Both the application and the models have their own virtual environments. To use the model for prediction, simply set up a venv of your choice and download the requrements.
For the application, fisrt change the directory to `app`, then create a venv for the application and intall its dependencies from `requirements.txt`

### Docker Setup

1. Clone the repository
```bash
git clone https://github.com/Gosia-Kwap/ML4IProject.git
cd app
```
2. Adjust the permission for the websocket
 In the `Dockerfile`, replace the hugging face id with `localhost:7860` in the following line:

 ```bash
 ENV BOKEH_ALLOW_WS_ORIGIN=juliabelloni-weather-forecasting.hf.space
 ``` 
 This will allow the connection to Websocket through localhost.

3. Build the docker image
```bash
docker build -t pollution-monitoring-app .
```
4. Run the docker container
```bash
docker run -p 7860:7860 pollution-monitoring-app
```

The app is also available on [Hugging Face](https://huggingface.co/spaces/Juliabelloni/weather-forecasting)