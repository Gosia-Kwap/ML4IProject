import panel as pn
import os
import pandas as pd
import plotly.graph_objs as go
from widgets import pollutant_selector

pn.extension('plotly', design='bootstrap', sizing_mode='stretch_width')

pollutants = ['NO2', 'O3']

# scaled so values are all 0-1
who_limits = {'NO2': 25, 'O3': 100} 


@pn.depends(pollutant_selector.param.value)
def generate_gauge(pollutant):
    path = os.path.join(os.getcwd(),'data', f'predictions_{pollutant}.csv')
    predictions = pd.read_csv(path)

    level = predictions[pollutant].iloc[-3]
    who_limit = who_limits[pollutant]

    if level < who_limit/3:
        color = 'green'
    elif who_limit/3 <= level <= (who_limit*2)/3:
        color = 'yellow'
    elif (2*who_limit)/3 <=level <= who_limit:
        color = 'orange'
    else:
        color = 'red'

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=level,
            title={"text": f'{pollutant} levels'},
            gauge={"axis": {"range": [0, who_limit]}, "bar": {"color": color}},
        )
    )
    return pn.pane.Plotly(fig)
