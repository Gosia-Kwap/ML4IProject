# ML4IProject
Project for course Machine Learning for Industry

## Data collecetion pipeline

1. Collect data from the tree stations in Utrecht
2. Train model on all data points (each set of 3 days for a given time frame is a separate datapoint for all stations)
3. The model will then be fed average from all three staions and make a prediction for the whole city. In case the stakeholders would be interested in a more local results, the model can be changed to make predictions based on results from each station. This might however, impart the performance, as some stations do not have information on all polutants.