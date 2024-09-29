# Monitoring and Forecasting Air Pollution in Utrecht using Machine Learning

This is the repository for air pollution forecasting for the Machine Learning for Industry course. 
For now, this repository only includes the data collection and data preprocessing part of the project.
In the future, model training, evaluation, deployment, the results, and the conclusion of the project can be found here. 

Using API's, the data has been collected from two governmental websites (RIVM and KNMI). This data was merged into one dataset to do feature engineering. 
Some additional features were created and the correlation between the final features was inspected, resulting in the removal of highly correlated features. 
Lagging features and rolling average features were added for more accurate prediction
Standardization was applied to the data to ensure fixed ranges of the data. 

## Instructions:

In the main, the weather stations that measure the pollutants and the weather can be adjusted. For now, these are set to measure the data for Utrecht. The period for which the model will be trained on can be adjusted too. The train, evaluation, and test set split as default is set to 70%, 20%, 10%.

## Docker instructions

### Docker build
In order to use docker, you need to install the docker desktop. After you have it, make sure the Dockerfile is pulled 
from the repo and up to date. Now, run
```
docker build -t app .
```
to build the docker image (~creating a virtual env). Once the docker is built, you will not need to rebuilt it,
unless the dockerfile is changed or new dependencies are added.

### Creating adn accessing the container
After you've build the docker image, you need to generate your own container (a room in a virtual env). You can do this 
by running
```commandline
docker run -it -d --name container_name app
```
(you can choose the name of your container, just remember it because you will need it to access the container)
Now you can run the container using
```commandline
docker exec -it container_name bash
```
Now you are in the container of our docker! You can use the terminal as normal and specify files to run. To leave the
container, just type in `exit`.