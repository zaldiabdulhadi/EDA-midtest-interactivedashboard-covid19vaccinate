# Run this app with `python app.py` and
# visit http://127.0.0.1:8050/ in your web browser.

import pandas as pd
from dash import Dash, dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px

df = pd.read_csv('data_cleaned.csv')

# Global Variables
region_names = df['region_name'].unique()

app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = 'CoVacciDash'

# App Layout
app.layout = dbc.Container([
    html.H2('CoVacciDash - COVID-19 and Vaccinate Interactive Dashboard', className='text-center my-4'),
    dbc.Row([
        dbc.Col([
            html.Label('Select Region'),
            dcc.Dropdown(
                id='region-dropdown',
                options=region_names,
                value=region_names[0],
                className='mb-2'
            ),
        ]),
    ]),
])


if __name__ == '__main__':
    app.run(debug=True)
