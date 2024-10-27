import pandas as pd
import datetime as dt
import os
import panel as pn
import plotly.graph_objs as go
from widgets import pollutant_selector
N_OUTLIERS=0

pn.extension('plotly', design='bootstrap', sizing_mode='stretch_width')
pollutants = ['NO2', 'O3']
who_limits = {'NO2': 25, 'O3': 100} 

#filter data based selections
def filter_data(selected_date, days_back, pollutant):
    df = pd.read_csv(os.getcwd(), 'data','merged.csv')
    df['date'] = pd.to_datetime(df['date'])
    end_date = pd.to_datetime(selected_date)
    start_date = end_date - pd.Timedelta(days=days_back)
    filtered_df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
    if not filtered_df.empty:
        return filtered_df[['date', pollutant]]
    else:
        return pd.DataFrame()
    
# Generates the WHO guideline data
def who_data(selected_date, days_back = 3, pollutant = 'NO2', next = False):
    if not next:
        who_df = pd.DataFrame(index=range(days_back +1), columns=['date', f'{pollutant}'])
        end_date = pd.to_datetime(selected_date)
        start_date = end_date - pd.Timedelta(days=days_back)
        who_df['date'] = pd.date_range(start=start_date, periods=days_back+1)
    else:
        who_df = pd.DataFrame(index=range(days_back), columns=['date', f'{pollutant}'])
        start_date = pd.to_datetime(selected_date)
        who_df['date'] = pd.date_range(start=start_date, periods=days_back)

    who_df[pollutant]=who_limits[pollutant]
    return who_df



# this is where the graph is generated, part of where the black box starts
@pn.depends(pollutant_selector.param.value)
def generate_prediction_plot(pollutant):
    predictions = pd.read_csv(os.getcwd(),f'predictions_{pollutant}.csv')
    predictions['date'] = pd.to_datetime(predictions['date'])
    today = predictions['date'].iloc[-3]


    # generating df with past data for plotting
    past_week = filter_data(today-dt.timedelta(2), days_back=6, pollutant=pollutant)
    past_week['date'] = pd.to_datetime(past_week['date'])
    past_week['date'] = past_week['date']+dt.timedelta(1)

    # appending first point of the prdictions -> get continuous line
    prediction = predictions[pollutant].iloc[-3]
    new_row = pd.DataFrame({'date': [today], f'{pollutant}': [prediction]})
    new_row['date'] = pd.to_datetime(new_row['date'])
    past_week = pd.concat([past_week, new_row], ignore_index=True)

    who_df_past = who_data(today-dt.timedelta(1), days_back=6, pollutant=pollutant)
    who_df_next_3 = who_data(today, days_back=3, pollutant=pollutant, next = True)
    who_df = pd.concat([who_df_past, who_df_next_3])


    # Create the interactive Plotly figure
    fig = go.Figure()

    fig.add_trace(go.Scatter(
            x=past_week['date'].iloc[:-1],
            y=past_week[pollutant].iloc[:-1],
            mode='markers+lines',
            name='Past Week Data',
            marker=dict(color='green', size=8),
            line=dict(color='green'),
            hovertemplate='<b>Date</b>: %{x}<br><b>Level</b>: %{y} µg/m³<extra></extra>'
        ))
    
    fig.add_shape(type="line",
              x0=past_week['date'].iloc[-2],
              y0=past_week[pollutant].iloc[-2],
              x1=past_week['date'].iloc[-1],
              y1=past_week[pollutant].iloc[-1],
              line=dict(color="green", width=2))

    # Add the prediction data
    fig.add_trace(go.Scatter(
        x=predictions['date'].iloc[-3:],
        y=predictions[pollutant].iloc[-3:],
        mode='markers+lines',
        name='Predicted Data',
        marker=dict(color='blue', size=8),
        line=dict(color='blue'),
        hovertemplate='<b>Date</b>: %{x}<br><b>Predicted Level</b>: %{y} µg/m³<extra></extra>'
    ))

    # Add the WHO guideline data
    fig.add_trace(go.Scatter(
        x=who_df['date'],
        y=who_df[pollutant],
        mode='markers+lines',
        name='WHO Guidelines',
        marker=dict(color='red', symbol='x', size=8),
        line=dict(dash='dash', color='red'),
        hovertemplate='<b>Date</b>: %{x}<br><b>WHO Level</b>: %{y} µg/m³<extra></extra>'
    ))

    # Update layout for better appearance
    fig.update_layout(
        title=f'Predicted trend of {pollutant.upper()} over the next 3 days',
        xaxis_title='Date',
        yaxis_title=f'{pollutant.upper()} levels (µg/m³)',
        hovermode='x',
        legend=dict(x=0.05, y=0.95),
        margin=dict(l=40, r=20, t=50, b=40),
        xaxis_tickangle=-45,
        template='plotly_white'
    )
    if prediction > who_limits[pollutant]:
        return pn.Column(
            pn.pane.Alert(f"The levels of {pollutant} today are dangerously high! Read more about the risks [here]""(https://www.who.int/news-room/feature-stories/detail/what-are-the-who-air-quality-guidelines) (to be opened in a new tab)", alert_type="danger"),
            pn.pane.Plotly(fig, config={'responsive': True}))
    else:
        return pn.Column(
            pn.pane.Alert(f"The levels of {pollutant} today are within the reccomended levels of the word health organization!", alert_type="success"),
            pn.pane.Plotly(fig, config={'responsive': True}))


# this is an easy layout with a title and the  graph
# do not bother about making it retty at this stage
# Layout: Combine the widgets and the plot
layout = pn.Column(
    pn.pane.Markdown("# Air Quality Trend Analysis"),
    pn.Row(pollutant_selector),
    generate_prediction_plot,
)

# Serve the layout
layout.servable()
