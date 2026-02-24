import dash
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px
import numpy as np

banks_data = {
    'Bank': ['ПриватБанк', 'Ощадбанк', 'Райффайзен', 'Укрексімбанк', 'Укргазбанк', 'ПУМБ', 'Монобанк'],
    'Assets': [550000, 300000, 150000, 220000, 180000, 110000, 95000],  # млн грн
    'Capital': [60000, 35000, 18000, 12000, 14000, 15000, 10000],  # млн грн
    'ROE': [35.5, 12.2, 25.4, -5.2, 8.5, 22.1, 40.2],  # % прибутковість
    'Liquidity': [110, 95, 150, 85, 105, 130, 120]  # % (LCR норма)
}
df = pd.DataFrame(banks_data)

app = dash.Dash(__name__)

app.layout = html.Div(style={'fontFamily': 'Segoe UI', 'padding': '40px', 'backgroundColor': '#f0f2f5'}, children=[
    html.H1("Рейтингування та моніторинг банківських установ", style={'textAlign': 'center'}),

    html.Div(style={'display': 'flex', 'gap': '30px'}, children=[
        html.Div(style={'flex': '1', 'background': 'white', 'padding': '25px', 'borderRadius': '15px'}, children=[
            html.H3("Пріоритети оцінювання"),
            html.Label("Вага Активів (Масштаб):"),
            dcc.Slider(id='w-assets', min=0, max=1, step=0.1, value=0.2),
            html.Label("Вага Капіталу (Стійкість):"),
            dcc.Slider(id='w-capital', min=0, max=1, step=0.1, value=0.4),
            html.Label("Вага ROE (Прибутковість):"),
            dcc.Slider(id='w-roe', min=0, max=1, step=0.1, value=0.2),
            html.Label("Вага Ліквідності:"),
            dcc.Slider(id='w-liq', min=0, max=1, step=0.1, value=0.2),

            html.Div(id='sum-warning', style={'marginTop': '20px', 'color': 'red', 'fontWeight': 'bold'})
        ]),


        html.Div(style={'flex': '2'}, children=[
            dcc.Graph(id='bank-ranking-chart')
        ])
    ]),

    html.Div(style={'marginTop': '30px'}, children=[
        dcc.Graph(id='profit-liquidity-scatter')
    ])
])


@app.callback(
    [Output('bank-ranking-chart', 'figure'),
     Output('profit-liquidity-scatter', 'figure'),
     Output('sum-warning', 'children')],
    [Input('w-assets', 'value'), Input('w-capital', 'value'),
     Input('w-roe', 'value'), Input('w-liq', 'value')]
)
def update_ranking(w1, w2, w3, w4):
    dff = df.copy()

    cols_to_norm = ['Assets', 'Capital', 'ROE', 'Liquidity']
    for col in cols_to_norm:
        dff[f'n_{col}'] = (dff[col] - dff[col].min()) / (dff[col].max() - dff[col].min())

    dff['Rating'] = (dff['n_Assets'] * w1 + dff['n_Capital'] * w2 + dff['n_ROE'] * w3 + dff['n_Liquidity'] * w4).round(
        3)
    dff = dff.sort_values(by='Rating', ascending=True)

    # Графік 1: Рейтинг (Bar chart)
    fig_bar = px.bar(dff, x='Rating', y='Bank', orientation='h',
                     title="Підсумковий рейтинг надійності та привабливості",
                     color='Rating', color_continuous_scale='Viridis')

    # Графік 2: Аналіз "Прибутковість vs Ліквідність"
    fig_scatter = px.scatter(dff, x='ROE', y='Liquidity', size='Assets', color='Bank',
                             title="Портфельний аналіз: Прибутковість проти Ліквідності",
                             text='Bank', labels={'ROE': 'Прибутковість (%)', 'Liquidity': 'Ліквідність (%)'})

    warning = "" if round(w1 + w2 + w3 + w4, 1) == 1.0 else f"Увага! Сума ваг: {round(w1 + w2 + w3 + w4, 1)}"

    return fig_bar, fig_scatter, warning


if __name__ == '__main__':
    app.run(debug=True)