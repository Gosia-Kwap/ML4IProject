import panel as pn
import datetime as dt

pollutants = ['NO2', 'O3']

# Widgets
day_selector = pn.widgets.DatePicker(name='Select Day', value=dt.date.today())
days_back_selector = pn.widgets.IntSlider(name='Days Back', start=1, end=30, value=7)
pollutant_selector = pn.widgets.Select(name='Select Pollutant', options=pollutants, value='O3')


username_input = pn.widgets.TextInput(name='Username')
password_input = pn.widgets.PasswordInput(name='Password')

login_button = pn.widgets.Button(name='Login', button_type='primary')
admin_login_button = pn.widgets.Button(name='Login as admin', button_type='primary')
logout_button = pn.widgets.Button(name='Logout', button_type='danger')
retry_button = pn.widgets.Button(name='Retry', button_type='primary')

select_graph = pn.widgets.Select(name='Select Graph', options=['Trend', 'Prediction'], value='Prediction')