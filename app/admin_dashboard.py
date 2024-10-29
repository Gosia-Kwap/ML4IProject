import panel as pn
import pandas as pd
from bokeh.plotting import figure
from bokeh.models import ColumnDataSource
from plots import generate_metrics_plot, outlier_alert, ground_truth_vs_model, counter
from widgets import pollutant_selector, logout_button

# Admin Page layout
admin_dashboard = pn.Column(
    pn.pane.Markdown("## <div style='text-align:center; font-size:32px;'>Admin Dashboard</div>"),
    pn.pane.Markdown("### Model Metrics"),
    pn.Row(outlier_alert,counter),
    pollutant_selector,
    pn.panel(generate_metrics_plot, sizing_mode='stretch_width', height=400),
    ground_truth_vs_model,
    logout_button
)