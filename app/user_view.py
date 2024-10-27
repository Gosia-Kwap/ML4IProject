import pandas as pd
import datetime as dt
from bokeh.models import ColumnDataSource
from bokeh.io import output_notebook
from bokeh.plotting import figure, show
import os

# import aiohttp
import panel as pn
import plotly.graph_objs as go
from widgets import pollutant_selector, day_selector, days_back_selector, pollutant_selector, admin_login_button, select_graph
# from plots import generate_trend_plot
from plots import generate_prediction_plot, generate_trend_plot
from clock import generate_gauge
from markdowns import markdown

@pn.depends(select_graph.param.value)
def display_selected_graph(graph_type):
    if graph_type == 'Trend':
        return trend_graph_view
    else:
        return predict_graph_view
    
trend_graph_view = pn.Column(
    pn.Row(day_selector, days_back_selector, pollutant_selector),
    pn.panel(generate_trend_plot)
)

predict_graph_view = pn.Column(
    pn.Row(pollutant_selector),
    pn.panel(generate_prediction_plot)
)


user_view = pn.Column(
    pn.Row(pn.pane.Markdown("## <div style='text-align:center; font-size:32px;'>Air Quality User Dashboard</div>"),admin_login_button),
    # pn.Card(, title="Admin Login", width=200),
    pn.Row(select_graph),
    pn.Row(display_selected_graph), # title="Graphs", width=1000),
    pn.Row(pn.Card(markdown, title="Information", width=300), 
           pn.Card(generate_gauge, title="Current Air Quality", width=300))
)

def go_back_to_user_view(content_area):
    content_area.clear()
    content_area.append(user_view)