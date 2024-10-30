import panel as pn
import plotly.graph_objects as go
import pandas as pd
import datetime as dt
import os
from data import filter_data, who_data, who_limits, first_date
from widgets import pollutant_selector, day_selector, days_back_selector
from bokeh.plotting import figure
from bokeh.models import ColumnDataSource

@pn.depends(day_selector.param.value, days_back_selector.param.value, pollutant_selector.param.value)
def generate_trend_plot(selected_date, days_back, pollutant):
    filtered_data = filter_data(selected_date, days_back, pollutant)
    
    if filtered_data.empty:
        return pn.pane.Markdown("#### No data available for the selected range.")
    
    yesterday = dt.date.today()-dt.timedelta(1)
    selected_date = pd.to_datetime(selected_date).date()
    if selected_date > yesterday:
        return pn.pane.Markdown("#### The selected day should be in the past.")
    
    who_df = who_data(selected_date, days_back, pollutant, next = False)

    # Create the interactive Plotly figure
    fig = go.Figure()

    # Add the recorded data
    fig.add_trace(go.Scatter(
        x=filtered_data['date'],
        y=filtered_data[pollutant],
        mode='markers+lines',
        name='Recorded Data',
        marker=dict(color='blue', size=8),
        line=dict(color='blue'),
        hovertemplate='<b>Date</b>: %{x}<br><b>Level</b>: %{y} µg/m³<extra></extra>'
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
        title=f'Trend of {pollutant.upper()} over the last {days_back} days',
        xaxis_title='Date',
        yaxis_title=f'{pollutant.upper()} levels (µg/m³)',
        hovermode='x',
        legend=dict(x=0.05, y=0.95),
        margin=dict(l=40, r=20, t=50, b=40),
        xaxis_tickangle=-45,
        template='plotly_white'
    )

    return pn.pane.Plotly(fig, config={'responsive': True})

@pn.depends(pollutant_selector.param.value)
def generate_prediction_plot(pollutant):
    predictions = pd.read_csv(os.path.join(os.getcwd(),'data',f'predictions_{pollutant}.csv'))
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


    if (prediction>who_limits[pollutant]):
        notification = pn.pane.Alert(f"The levels of {pollutant} are dangerously high!", alert_type="danger")
        pn.Column(notification,
        sizing_mode="stretch_width"
        )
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


@pn.depends(pollutant_selector.param.value)
def outlier_alert(pollutant):
    path = os.path.join(os.getcwd(), 'data', f'outliers_{pollutant}.csv')
    outliers = pd.read_csv(path)
    if outliers[f'is_outlier_{pollutant}'].iloc[-1]:
        return pn.pane.Alert(f"The levels of {pollutant} are outliers, the predictions might not be accurate!", alert_type="danger")
@pn.depends(pollutant_selector.param.value)
def counter(pollutant):
    path = os.path.join(os.getcwd(), 'data', f'outliers_{pollutant}.csv')
    counter = pd.read_csv(path)
    counter = counter.tail(30)
    out_of_minmax = sum(counter[f' is_out_minmax_{pollutant}'])
    outlier_count = sum(counter[f'is_outlier_{pollutant}'])
    minmax = pn.Card(
        pn.indicators.Number(value=out_of_minmax, default_color='black', name='N° of out of minmax datapoints', format='{value}%'),
        styles={'background': 'lightred'},
        hide_header=True,
        width=160
    )
    outlier = pn.Card(
        pn.indicators.Number(value=outlier_count, default_color='black', name='N° of outlier datapoints', format='{value}%'),
        styles={'background': 'lightred'},
        hide_header=True,
        width=160
    )
    return pn.Row(minmax, outlier)

def create_model_metric_plot(metric_name, pollutant):
    df = pd.read_csv(os.path.join(os.getcwd(),'data',f'metrics_results_{pollutant}.csv'))
    df.reset_index(inplace=True)  # Make sure 'date' is now a column
    # Ensure 'date' is in datetime format
    df['date'] = pd.to_datetime(df['date'])
    source = ColumnDataSource(df)
    p = figure(title=f'Average {metric_name} Over Time', x_axis_label='Date', y_axis_label=metric_name,
               x_axis_type='datetime', width=400, height=300)
    p.line('date', metric_name, source=source, line_width=2, legend_label=metric_name, color='navy')
    p.circle('date', metric_name, source=source, size=6, color='orange', alpha=0.5)
    p.legend.location = 'top_left'
    return p


@pn.depends(pollutant_selector.param.value)
def generate_metrics_plot(pollutant):
    plot1 = create_model_metric_plot('MSE', pollutant)
    plot2 = create_model_metric_plot('MAE', pollutant)
    plot3 = create_model_metric_plot('R2', pollutant)

    # Create a layout for the plots
    layout = pn.Row(
        plot1,
        plot2,
        plot3,
    )
    return layout

@pn.depends(pollutant_selector.param.value)
def ground_truth_vs_model(pollutant):
    merge = pd.read_csv(os.path.join(os.getcwd(), 'data', 'merged.csv'))
    merge = merge.tail(20)
    merge['date']= pd.to_datetime(merge['date'])
    merge['date'] = merge['date'] + dt.timedelta(1)
    merge.reset_index

    prdictions = first_date(pollutant)
    
    
    # Create the interactive Plotly figure
    fig = go.Figure()

    # Add the recorded data
    fig.add_trace(go.Scatter(
        x=merge['date'],
        y=merge[pollutant],
        mode='markers+lines',
        name='Recorded Data',
        marker=dict(color='blue', size=8),
        line=dict(color='blue'),
        hovertemplate='<b>Date</b>: %{x}<br><b>Level</b>: %{y} µg/m³<extra></extra>'
    ))
    
    # Add the WHO guideline data
    fig.add_trace(go.Scatter(
        x=prdictions['date'],
        y=prdictions[pollutant],
        mode='markers+lines',
        name='Model Predictions',
        marker=dict(color='red', symbol='x', size=8),
        line=dict(dash='dash', color='red'),
        hovertemplate='<b>Date</b>: %{x}<br><b>Model predicted level</b>: %{y} µg/m³<extra></extra>'
    ))

    # Update layout for better appearance
    fig.update_layout(
        title=f'Model predictions vs Ground truth for {pollutant.upper()}',
        xaxis_title='Date',
        yaxis_title=f'{pollutant.upper()} levels (µg/m³)',
        hovermode='x',
        legend=dict(x=0.05, y=0.95),
        margin=dict(l=40, r=20, t=50, b=40),
        xaxis_tickangle=-45,
        template='plotly_white'
    )

    return pn.pane.Plotly(fig, config={'responsive': True})

