import pandas as pd
import datetime as dt
from bokeh.models import ColumnDataSource
from bokeh.io import output_notebook
from bokeh.plotting import figure, show
import os

# import aiohttp
import panel as pn
import plotly.graph_objs as go
from admin_dashboard import admin_dashboard
from widgets import pollutant_selector, day_selector, days_back_selector, pollutant_selector, admin_login_button, login_button, logout_button, retry_button
from data import filter_data, who_data
from login import show_login_panel, show_dashboard
from user_view import user_view, go_back_to_user_view


df = pd.read_csv(os.path.join(os.getcwd(),'data', 'merged.csv'))
df['date'] = pd.to_datetime(df['date'])


pn.extension('plotly', design='bootstrap', sizing_mode='stretch_width')
pollutants = ['NO2', 'O3']

# Add button functionalities

logout_button.on_click(lambda event: go_back_to_user_view(content_area))
retry_button.on_click(lambda event: show_login_panel(content_area))
login_button.on_click(lambda event: show_dashboard(content_area))


####################################### Actual App ##############################################
main_view = pn.template.BootstrapTemplate(title="Pollution Prediction System")

# Create a content area as a Column
content_area = pn.Column()  # This will be the dynamic content area
content_area.append(user_view)  # Start with the user_dashboard
admin_login_button.on_click(lambda event: show_login_panel(content_area))

# Place the content area in the main view
main_view.main.append(content_area)  # Add the content area to the main view

# Serve the app
main_view.servable()
