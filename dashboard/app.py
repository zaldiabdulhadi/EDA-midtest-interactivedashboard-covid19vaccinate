import pandas as pd
from dash import Dash, dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

df = pd.read_csv('df_final.csv')

nama_provinsi = df['Provinsi'].unique()

# ==================== PERSIAPAN DATA ====================
df['Date'] = pd.to_datetime(df['Date'])
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
df['Month_Name'] = df['Date'].dt.strftime('%B')
df['Quarter'] = df['Date'].dt.quarter

# Dapatkan rentang tanggal dataset
min_date = df['Date'].min()
max_date = df['Date'].max()
total_days = (max_date - min_date).days

# Agregasi data per hari per provinsi
df_agg = df.groupby(['Provinsi', 'Date']).agg({
    'vaksin_1': 'sum',
    'vaksin_2': 'sum',
    'vaksin_3': 'sum',
    'KASUS': 'sum',
    'SEMBUH': 'sum',
    'MENINGGAL': 'sum',
}).reset_index()

df_agg = df_agg.sort_values(['Provinsi', 'Date'])
df_agg['Year'] = df_agg['Date'].dt.year
df_agg['Month'] = df_agg['Date'].dt.month
df_agg['Month_Name'] = df_agg['Date'].dt.strftime('%B')

# Hitung kumulatif
df_agg['kumulatif_vaksin_1'] = df_agg.groupby('Provinsi')['vaksin_1'].cumsum()
df_agg['kumulatif_vaksin_2'] = df_agg.groupby('Provinsi')['vaksin_2'].cumsum()
df_agg['kumulatif_vaksin_3'] = df_agg.groupby('Provinsi')['vaksin_3'].cumsum()
df_agg['kumulatif_total_vaksin'] = df_agg['kumulatif_vaksin_1'] + df_agg['kumulatif_vaksin_2'] + df_agg['kumulatif_vaksin_3']
df_agg['kumulatif_kasus'] = df_agg.groupby('Provinsi')['KASUS'].cumsum()
df_agg['kumulatif_sembuh'] = df_agg.groupby('Provinsi')['SEMBUH'].cumsum()
df_agg['kumulatif_meninggal'] = df_agg.groupby('Provinsi')['MENINGGAL'].cumsum()

# Hitung kasus aktif KUMULATIF (DIRAWAT) untuk stacked area
df_agg['kumulatif_dirawat'] = df_agg['kumulatif_kasus'] - df_agg['kumulatif_sembuh'] - df_agg['kumulatif_meninggal']
df_agg['kumulatif_dirawat'] = df_agg['kumulatif_dirawat'].clip(lower=0)

# Data agregat per provinsi untuk bar chart
prov_sum = df.groupby('Provinsi')[['vaksin_1', 'vaksin_2','vaksin_3', 'KASUS', 'SEMBUH', 'MENINGGAL']].agg('sum')
prov_sum['total_vaksin'] = prov_sum['vaksin_1'] + prov_sum['vaksin_2'] + prov_sum['vaksin_3']
prov_sum = prov_sum.sort_values('total_vaksin', ascending=False)
prov_sum_reset = prov_sum.reset_index()

# Data untuk analisis musiman (agregat per bulan)
df_monthly = df.groupby(['Year', 'Month', 'Month_Name']).agg({
    'KASUS': 'sum',
    'vaksin_1': 'sum',
    'vaksin_2': 'sum',
    'vaksin_3': 'sum'
}).reset_index()
df_monthly['total_vaksin'] = df_monthly['vaksin_1'] + df_monthly['vaksin_2'] + df_monthly['vaksin_3']

# Data untuk top 5 terbanyak dan terendah
prov_kasus = df.groupby('Provinsi')['KASUS'].sum().reset_index()
prov_kasus = prov_kasus.sort_values('KASUS', ascending=True)
top5_terbanyak = prov_kasus.head(5)
top5_terendah = prov_kasus.tail(5).sort_values('KASUS', ascending=True)

# Metrics Card
total_vaksinasi = prov_sum['total_vaksin'].sum()
total_kasus = prov_sum['KASUS'].sum()
total_sembuh = prov_sum['SEMBUH'].sum()
total_meninggal = prov_sum['MENINGGAL'].sum()
jumlah_provinsi = len(nama_provinsi)

# ==================== DASH APP ====================
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME])
app.title = 'Dashboard Pemantauan Vaksinasi COVID-19'

server = app.server


# App Layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1('Dashboard Pemantauan Vaksinasi COVID-19', 
                   className='text-center text-primary fw-bold mb-2'),
            html.P('Analisis Data Vaksinasi dan Kasus COVID-19 di Indonesia', 
                  className='text-center text-muted mb-4'),
        ], width=12)
    ]),
    
    # Dataset Information Banner
    dbc.Row([
        dbc.Col([
            dbc.Alert([
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.I(className='fas fa-calendar-alt fa-lg me-2'),
                            html.Span('Periode Dataset:', className='fw-bold me-2'),
                            html.Span(f"{min_date.strftime('%d %B %Y')} - {max_date.strftime('%d %B %Y')}", 
                                     className='text-dark')
                        ])
                    ], width=4, className='text-center'),
                    
                    dbc.Col([
                        html.Div([
                            html.I(className='fas fa-clock fa-lg me-2'),
                            html.Span('Durasi:', className='fw-bold me-2'),
                            html.Span(f"{total_days} hari", className='text-dark')
                        ])
                    ], width=4, className='text-center'),
                    
                    dbc.Col([
                        html.Div([
                            html.I(className='fas fa-map-marked-alt fa-lg me-2'),
                            html.Span('Cakupan:', className='fw-bold me-2'),
                            html.Span(f"{jumlah_provinsi} Provinsi", className='text-dark')
                        ])
                    ], width=4, className='text-center'),
                ], align='center')
            ], color='info', className='mb-4 shadow-sm')
        ], width=12)
    ]),
    
    # Metrics Cards
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.I(className='fas fa-syringe fa-2x text-success mb-2'),
                    html.H3(f'{total_vaksinasi:,.0f}', className='text-success fw-bold mb-0'),
                    html.P('Total Vaksinasi', className='text-muted mb-0')
                ])
            ], className='text-center shadow-sm')
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.I(className='fas fa-virus fa-2x text-danger mb-2'),
                    html.H3(f'{total_kasus:,.0f}', className='text-danger fw-bold mb-0'),
                    html.P('Total Kasus', className='text-muted mb-0')
                ])
            ], className='text-center shadow-sm')
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.I(className='fas fa-heart fa-2x text-info mb-2'),
                    html.H3(f'{total_sembuh:,.0f}', className='text-info fw-bold mb-0'),
                    html.P('Total Sembuh', className='text-muted mb-0')
                ])
            ], className='text-center shadow-sm')
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.I(className='fas fa-cross fa-2x text-secondary mb-2'),
                    html.H3(f'{total_meninggal:,.0f}', className='text-secondary fw-bold mb-0'),
                    html.P('Total Meninggal', className='text-muted mb-0')
                ])
            ], className='text-center shadow-sm')
        ], width=3),
    ], className='mb-4'),
    
    html.Hr(),
    
    # Section: Top 5 Provinsi
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5('📊 Top 5 Provinsi Kasus Terbanyak & Terendah', className='mb-0 fw-bold')
                ]),
                dbc.CardBody([
                    dcc.Graph(id='top5-bar-chart', style={'height': '600px'})
                ])
            ], className='shadow-sm')
        ], width=12),
    ], className='mb-4'),

    
    # Section 1: Bar Chart
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5('Total Vaksinasi per Provinsi', className='mb-0 fw-bold')
                ]),
                dbc.CardBody([
                    dcc.Graph(id='bar-top-vaksinasi', style={'height': '500px'})
                ])
            ], className='shadow-sm')
        ], width=12)
    ], className='mb-4'),
    
    # Section 2: Time Series per Jenis Vaksin
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5('Tren Vaksinasi per Dosis', className='mb-0 fw-bold')
                ]),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Label('Pilih Jenis Vaksin:', className='fw-bold mb-2'),
                            dcc.Dropdown(
                                id='vaksin-dropdown',
                                options=[
                                    {'label': '💉 Vaksin Dosis 1', 'value': 'vaksin_1'},
                                    {'label': '💉 Vaksin Dosis 2', 'value': 'vaksin_2'},
                                    {'label': '💉 Vaksin Dosis 3', 'value': 'vaksin_3'},
                                ],
                                value='vaksin_1',
                                clearable=False,
                                className='mb-3'
                            ),
                        ], width=3),
                    ]),
                    dcc.Graph(id='line-time-series', style={'height': '500px'})
                ])
            ], className='shadow-sm')
        ], width=12)
    ], className='mb-4'),
    
    # Section 3: Spatio-Temporal Analysis (Heatmap)
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5('🗺️ Analisis Spatio-Temporal Kasus per Provinsi per Waktu', className='mb-0 fw-bold')
                ]),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Label('Pilih Top N Provinsi:', className='fw-bold mb-2'),
                            dcc.Slider(
                                id='top-n-slider',
                                min=5,
                                max=20,
                                step=5,
                                value=10,
                                marks={5: '5', 10: '10', 15: '15', 20: '20'},
                                className='mb-3'
                            ),
                        ], width=6),
                    ]),
                    dcc.Graph(id='heatmap-spatiotemporal', style={'height': '600px'})
                ])
            ], className='shadow-sm')
        ], width=12)
    ], className='mb-4'),
    
    # Section 4: Analisis Komprehensif per Provinsi (GABUNGAN SEMUA)
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5('📊 Analisis Komprehensif', className='mb-0 fw-bold')
                ]),
                dbc.CardBody([
                    # Filter Tunggal untuk Semua
                    dbc.Row([
                        dbc.Col([
                            html.Label('Pilih Provinsi untuk Analisis Lengkap:', className='fw-bold mb-2'),
                            dcc.Dropdown(
                                id='provinsi-master-dropdown',
                                options=[{'label': '🌐 Semua Provinsi (Nasional)', 'value': 'ALL'}] + 
                                        [{'label': f'📍 {str.title(prov)}', 'value': prov} for prov in sorted(nama_provinsi)],
                                value='ALL',
                                clearable=False,
                                className='mb-4'
                            ),
                        ], xs=12, sm=12, md=6, lg=4),
                    ]),
                    
                    # Row 1: Polar & Dual Axis
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardBody([
                                    html.H6('🔄 Pola Kasus per Bulan', className='text-center mb-3 fw-bold text-primary'),
                                    dcc.Graph(id='polar-seasonal', style={'height': '450px'})
                                ])
                            ], className='border-0 bg-light')
                        ], width=6),
                        dbc.Col([
                            dbc.Card([
                                dbc.CardBody([
                                    html.H6('📈 Tren Vaksinasi vs Kasus', className='text-center mb-3 fw-bold text-primary'),
                                    dcc.Graph(id='dual-axis-bivariat', style={'height': '450px'})
                                ])
                            ], className='border-0 bg-light')
                        ], width=6),
                    ], className='mb-4'),
                    
                    # Row 2: Stacked Area Chart
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardBody([
                                    html.H6('📊 Distribusi Jenis Vaksin (Dosis 1, 2, 3)', className='text-center mb-3 fw-bold text-primary'),
                                    dcc.Graph(id='stacked-area-chart', config={'responsive': True})
                                ])
                            ], className='border-0 bg-light')
                        ], width=12)
                    ], className='mb-4'),
                    
                    # Row 3: KPI Table & Insight
                    dbc.Row([
                        dbc.Col([
                            html.H6('📋 Ringkasan KPI & Insight', className='mb-3 fw-bold text-primary text-center'),
                            html.Div(id='kpi-table', className='mb-4')
                        ], width=12)
                    ]),
                    
                    dbc.Row([
                        dbc.Col([
                            dbc.Alert(
                                id='dynamic-insight',
                                color='info',
                                className='shadow-sm'
                            )
                        ], width=12)
                    ])
                ])
            ], className='shadow-sm')
        ], width=12)
    ], className='mb-4'),

], fluid=True, style={'backgroundColor': '#f8f9fa', 'padding': '20px'})

# ==================== CALLBACKS ====================

# Callback: Top 5 Bar Chart
@app.callback(
    Output('top5-bar-chart', 'figure'),
    Input('top5-bar-chart', 'id')
)
def update_top5_bar(_):
    # Gabungkan data top 5 terbanyak dan terendah
    top5_terbanyak_copy = top5_terbanyak.copy()
    top5_terendah_copy = top5_terendah.copy()
    
    top5_terbanyak_copy['Kategori'] = 'Terbanyak'
    top5_terendah_copy['Kategori'] = 'Terendah'
    
    combined = pd.concat([top5_terbanyak_copy, top5_terendah_copy])
    combined['Provinsi_Title'] = combined['Provinsi'].apply(str.title)
    
    # Buat subplot dengan 2 bar chart
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('🟢 Top 5 Kasus Terendah', '🔴 Top 5 Kasus Terbanyak'),
        vertical_spacing=0.15,
        row_heights=[0.5, 0.5]
    )
    
    # Bar chart untuk top 5 terbanyak
    fig.add_trace(
        go.Bar(
            x=top5_terbanyak_copy['KASUS'],
            y=top5_terbanyak_copy['Provinsi'].apply(str.title),
            orientation='h',
            marker=dict(
                color=top5_terbanyak_copy['KASUS'],
                colorscale='Greens',
                showscale=False
            ),
            text=top5_terbanyak_copy['KASUS'].apply(lambda x: f'{x:,.0f}'),
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Kasus: %{x:,.0f}<extra></extra>',
            showlegend=False
        ),
        row=1, col=1
    )
    
    # Bar chart untuk top 5 terendah
    fig.add_trace(
        go.Bar(
            x=top5_terendah_copy['KASUS'],
            y=top5_terendah_copy['Provinsi'].apply(str.title),
            orientation='h',
            marker=dict(
                color=top5_terendah_copy['KASUS'],
                colorscale='Reds',
                showscale=False
            ),
            text=top5_terendah_copy['KASUS'].apply(lambda x: f'{x:,.0f}'),
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Kasus: %{x:,.0f}<extra></extra>',
            showlegend=False
        ),
        row=2, col=1
    )
    
    # Update layout
    fig.update_xaxes(title_text="Jumlah Kasus", showgrid=True, gridcolor='lightgray', row=1, col=1)
    fig.update_xaxes(title_text="Jumlah Kasus", showgrid=True, gridcolor='lightgray', row=2, col=1)
    fig.update_yaxes(title_text="", row=1, col=1)
    fig.update_yaxes(title_text="", row=2, col=1)
    
    fig.update_layout(
        height=600,
        plot_bgcolor='white',
        margin=dict(t=40, b=20, l=20, r=20),
        font=dict(size=11)
    )
    
    return fig

# Callback 1: Bar Chart
@app.callback(
    Output('bar-top-vaksinasi', 'figure'),
    Input('bar-top-vaksinasi', 'id')
)
def update_bar_chart(_):
    fig = px.bar(prov_sum_reset, 
                 x='Provinsi', 
                 y='total_vaksin',
                 title='',
                 labels={'total_vaksin': 'Total Vaksinasi', 'Provinsi': 'Provinsi'},
                 color='total_vaksin',
                 color_continuous_scale='Blues',
                 text='total_vaksin')
    
    fig.update_traces(
        texttemplate='%{text:,.0f}', 
        textposition='outside',
        hovertemplate='<b>%{x}</b><br>Total Vaksinasi: %{y:,.0f}<extra></extra>'
    )
    
    fig.update_layout(
        xaxis_tickangle=-45,
        plot_bgcolor='white',
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='lightgray', tickformat=',.0f'),
        showlegend=False,
        margin=dict(t=20, b=100)
    )
    
    return fig

# Callback 2: Time Series
@app.callback(
    Output('line-time-series', 'figure'),
    Input('vaksin-dropdown', 'value')
)
def update_time_series(selected_vaksin):
    kumulatif_col = f'kumulatif_{selected_vaksin}'
    fig = go.Figure()
    
    top_provinsi = df_agg.groupby('Provinsi')[kumulatif_col].max().nlargest(10).index
    colors = px.colors.qualitative.Set3
    
    for idx, provinsi in enumerate(top_provinsi):
        prov_data = df_agg[df_agg['Provinsi'] == provinsi].sort_values('Date')
        
        fig.add_trace(go.Scatter(
            x=prov_data['Date'],
            y=prov_data[kumulatif_col],
            mode='lines',
            name=str.title(provinsi),
            line=dict(width=2.5, color=colors[idx % len(colors)]),
            hovertemplate='<b>%{fullData.name}</b><br>Tanggal: %{x|%d %b %Y}<br>Jumlah: %{y:,.0f}<extra></extra>'
        ))
    
    fig.update_layout(
        title='',
        xaxis_title='Tanggal',
        yaxis_title='Jumlah Kumulatif Vaksinasi',
        hovermode='closest',
        plot_bgcolor='white',
        xaxis=dict(showgrid=True, gridcolor='lightgray', gridwidth=0.5),
        yaxis=dict(showgrid=True, gridcolor='lightgray', gridwidth=0.5, tickformat=',.0f'),
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.01,
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='lightgray',
            borderwidth=1
        ),
        margin=dict(t=20)
    )
    
    return fig

# Callback 3: Spatio-Temporal Heatmap
@app.callback(
    Output('heatmap-spatiotemporal', 'figure'),
    Input('top-n-slider', 'value')
)
def update_heatmap(top_n):
    # Agregat per provinsi per bulan
    df_heatmap = df.groupby(['Provinsi', 'Year', 'Month', 'Month_Name']).agg({
        'KASUS': 'sum'
    }).reset_index()
    
    df_heatmap['YearMonth'] = df_heatmap['Year'].astype(str) + '-' + df_heatmap['Month'].astype(str).str.zfill(2)
    
    # Ambil top N provinsi berdasarkan total kasus
    top_prov = df.groupby('Provinsi')['KASUS'].sum().nlargest(top_n).index
    df_heatmap_filtered = df_heatmap[df_heatmap['Provinsi'].isin(top_prov)]
    
    # Pivot untuk heatmap
    pivot_data = df_heatmap_filtered.pivot_table(
        index='Provinsi',
        columns='YearMonth',
        values='KASUS',
        fill_value=0
    )
    
    fig = go.Figure(data=go.Heatmap(
        z=pivot_data.values,
        x=pivot_data.columns,
        y=[str.title(p) for p in pivot_data.index],
        colorscale='Reds',
        hovertemplate='Provinsi: %{y}<br>Periode: %{x}<br>Kasus: %{z:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='',
        xaxis_title='Periode (Tahun-Bulan)',
        yaxis_title='Provinsi',
        plot_bgcolor='white',
        xaxis=dict(tickangle=-45),
        height=600
    )
    
    return fig

# Callback 4-7: Master Callback untuk Semua Grafik di Section Komprehensif
@app.callback(
    [Output('polar-seasonal', 'figure'),
     Output('dual-axis-bivariat', 'figure'),
     Output('stacked-area-chart', 'figure'),
     Output('kpi-table', 'children'),
     Output('dynamic-insight', 'children')],
    Input('provinsi-master-dropdown', 'value')
)
def update_comprehensive_analysis(selected_provinsi):
    # Tentukan apakah nasional atau provinsi
    is_national = (selected_provinsi == 'ALL')
    
    # ========== POLAR CHART ==========
    if is_national:
        df_prov = df.copy()
    else:
        df_prov = df[df['Provinsi'] == selected_provinsi]
    
    df_seasonal = df_prov.groupby('Month').agg({'KASUS': 'mean'}).reset_index()
    df_seasonal = df_seasonal.sort_values('Month')
    
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 
                   'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
    
    all_months = pd.DataFrame({'Month': range(1, 13)})
    df_seasonal = all_months.merge(df_seasonal, on='Month', how='left').fillna(0)
    
    fig_polar = go.Figure()
    fig_polar.add_trace(go.Scatterpolar(
        r=df_seasonal['KASUS'].tolist() + [df_seasonal['KASUS'].iloc[0]],
        theta=month_names + [month_names[0]],
        fill='toself',
        name='Kasus COVID',
        line=dict(color='#e74c3c', width=2),
        fillcolor='rgba(231, 76, 60, 0.3)',
        hovertemplate='<b>%{theta}</b><br>Rata-rata Kasus: %{r:,.0f}<extra></extra>'
    ))
    
    fig_polar.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, df_seasonal['KASUS'].max() * 1.1] if df_seasonal['KASUS'].max() > 0 else [0, 100]
            )
        ),
        showlegend=False,
        title='',
        height=450,
        margin=dict(t=20, b=20)
    )
    
    # Dual Axis
    if is_national:
        prov_data = df_agg.groupby('Date').agg({
            'kumulatif_total_vaksin': 'sum',
            'kumulatif_kasus': 'sum'
        }).reset_index().sort_values('Date')
    else:
        prov_data = df_agg[df_agg['Provinsi'] == selected_provinsi].copy()
        prov_data = prov_data.sort_values('Date')
    
    fig_dual = go.Figure()
    
    fig_dual.add_trace(go.Scatter(
        x=prov_data['Date'], 
        y=prov_data['kumulatif_total_vaksin'],
        name='Total Vaksinasi',
        yaxis='y',
        line=dict(color='#27ae60', width=3),
        fill='tozeroy',
        fillcolor='rgba(39, 174, 96, 0.1)',
        hovertemplate='<b>Vaksinasi</b><br>%{x|%d %b %Y}<br>%{y:,.0f}<extra></extra>'
    ))
    
    fig_dual.add_trace(go.Scatter(
        x=prov_data['Date'], 
        y=prov_data['kumulatif_kasus'],
        name='Total Kasus',
        yaxis='y2',
        line=dict(color='#e74c3c', width=3),
        fill='tozeroy',
        fillcolor='rgba(231, 76, 60, 0.1)',
        hovertemplate='<b>Kasus</b><br>%{x|%d %b %Y}<br>%{y:,.0f}<extra></extra>'
    ))
    
    fig_dual.update_layout(
        title='',
        xaxis=dict(title='Tanggal', showgrid=True, gridcolor='lightgray'),
        yaxis=dict(
            title=dict(text='Jumlah Vaksinasi', font=dict(color='#27ae60')),
            side='left',
            showgrid=True,
            gridcolor='lightgray',
            tickformat=',.0f'
        ),
        yaxis2=dict(
            title=dict(text='Jumlah Kasus', font=dict(color='#e74c3c')),
            overlaying='y',
            side='right',
            showgrid=False,
            tickformat=',.0f'
        ),
        hovermode='x unified',
        plot_bgcolor='white',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='lightgray',
            borderwidth=1
        ),
        height=450,
        margin=dict(t=20, b=40)
    )
    
    # Stacked Area
    if is_national:
        stacked_data = df_agg.groupby('Date').agg({
            'kumulatif_vaksin_1': 'sum',
            'kumulatif_vaksin_2': 'sum',
            'kumulatif_vaksin_3': 'sum'
        }).reset_index().sort_values('Date')
    else:
        stacked_data = df_agg[df_agg['Provinsi'] == selected_provinsi].sort_values('Date').copy()
    
    fig_stacked = go.Figure()
    
    fig_stacked.add_trace(go.Scatter(
        x=stacked_data['Date'],
        y=stacked_data['kumulatif_vaksin_1'],
        mode='lines',
        name='Vaksin Dosis 1',
        stackgroup='one',
        fillcolor='rgba(52, 152, 219, 0.7)',
        line=dict(width=0.5, color='#3498db'),
        hovertemplate='<b>Dosis 1</b><br>%{x|%d %b %Y}<br>%{y:,.0f}<extra></extra>'
    ))
    
    fig_stacked.add_trace(go.Scatter(
        x=stacked_data['Date'],
        y=stacked_data['kumulatif_vaksin_2'],
        mode='lines',
        name='Vaksin Dosis 2',
        stackgroup='one',
        fillcolor='rgba(46, 204, 113, 0.7)',
        line=dict(width=0.5, color='#2ecc71'),
        hovertemplate='<b>Dosis 2</b><br>%{x|%d %b %Y}<br>%{y:,.0f}<extra></extra>'
    ))
    
    fig_stacked.add_trace(go.Scatter(
        x=stacked_data['Date'],
        y=stacked_data['kumulatif_vaksin_3'],
        mode='lines',
        name='Vaksin Dosis 3',
        stackgroup='one',
        fillcolor='rgba(155, 89, 182, 0.7)',
        line=dict(width=0.5, color='#9b59b6'),
        hovertemplate='<b>Dosis 3</b><br>%{x|%d %b %Y}<br>%{y:,.0f}<extra></extra>'
    ))
    
    fig_stacked.update_layout(
        title='',
        xaxis_title='Tanggal',
        yaxis_title='Jumlah Vaksinasi (Kumulatif)',
        hovermode='x unified',
        plot_bgcolor='white',
        xaxis=dict(showgrid=True, gridcolor='lightgray'),
        yaxis=dict(showgrid=True, gridcolor='lightgray', tickformat=',.0f'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='lightgray',
            borderwidth=1
        ),
        margin=dict(t=40, l=50, r=50, b=50),
        autosize=True
    )
    
    # Tabel KPI dan Insight
    if is_national:
        prov_data_kpi = df.copy()
        prov_agg_kpi = df_agg.copy()
        provinsi_title = 'Nasional (Semua Provinsi)'
    else:
        prov_data_kpi = df[df['Provinsi'] == selected_provinsi]
        prov_agg_kpi = df_agg[df_agg['Provinsi'] == selected_provinsi]
        provinsi_title = str.title(selected_provinsi)
    
    # Hitung KPI
    total_vaksin_1 = prov_data_kpi['vaksin_1'].sum()
    total_vaksin_2 = prov_data_kpi['vaksin_2'].sum()
    total_vaksin_3 = prov_data_kpi['vaksin_3'].sum()
    total_vaksin = total_vaksin_1 + total_vaksin_2 + total_vaksin_3
    total_kasus = prov_data_kpi['KASUS'].sum()
    total_sembuh = prov_data_kpi['SEMBUH'].sum()
    total_meninggal = prov_data_kpi['MENINGGAL'].sum()
    
    tingkat_sembuh = (total_sembuh / total_kasus * 100) if total_kasus > 0 else 0
    tingkat_meninggal = (total_meninggal / total_kasus * 100) if total_kasus > 0 else 0
    
    if is_national:
        jumlah_hari = df_agg.groupby('Date').size().count()
    else:
        jumlah_hari = prov_agg_kpi['Date'].nunique()
    rata_kasus_perhari = total_kasus / jumlah_hari if jumlah_hari > 0 else 0
    
    monthly_kasus = prov_data_kpi.groupby('Month_Name')['KASUS'].sum()
    if not monthly_kasus.empty:
        bulan_tertinggi = monthly_kasus.idxmax()
        kasus_tertinggi = monthly_kasus.max()
    else:
        bulan_tertinggi = 'N/A'
        kasus_tertinggi = 0
    
    if not is_national:
        all_prov_kasus = df.groupby('Provinsi')['KASUS'].sum().sort_values(ascending=False)
        ranking = list(all_prov_kasus.index).index(selected_provinsi) + 1
        total_provinsi = len(all_prov_kasus)
        ranking_text = f'#{ranking} dari {total_provinsi} provinsi'
    else:
        ranking_text = 'N/A (Data Nasional)'
    
    kpi_data = {
        'Indikator': [
            '💉 Total Vaksin Dosis 1',
            '💉 Total Vaksin Dosis 2',
            '💉 Total Vaksin Dosis 3',
            '💉 Total Vaksinasi',
            '🦠 Total Kasus COVID-19',
            '❤️ Total Sembuh',
            '⚫ Total Meninggal',
            '📊 Tingkat Kesembuhan',
            '📊 Tingkat Kematian',
            '📈 Rata-rata Kasus/Hari',
            '📅 Bulan Kasus Tertinggi',
            '🏆 Ranking Nasional'
        ],
        'Nilai': [
            f'{total_vaksin_1:,.0f}',
            f'{total_vaksin_2:,.0f}',
            f'{total_vaksin_3:,.0f}',
            f'{total_vaksin:,.0f}',
            f'{total_kasus:,.0f}',
            f'{total_sembuh:,.0f}',
            f'{total_meninggal:,.0f}',
            f'{tingkat_sembuh:.2f}%',
            f'{tingkat_meninggal:.2f}%',
            f'{rata_kasus_perhari:.0f}',
            f'{bulan_tertinggi} ({kasus_tertinggi:,.0f} kasus)',
            ranking_text
        ]
    }
    
    kpi_table = dbc.Table([
        html.Thead([
            html.Tr([
                html.Th('Indikator Kinerja (KPI)', style={'width': '50%'}),
                html.Th('Nilai', style={'width': '50%'})
            ])
        ]),
        html.Tbody([
            html.Tr([
                html.Td(kpi_data['Indikator'][i], style={'fontWeight': 'bold'}),
                html.Td(kpi_data['Nilai'][i])
            ]) for i in range(len(kpi_data['Indikator']))
        ])
    ], bordered=True, hover=True, striped=True, className='mb-0')
    
    # Generate insight
    if is_national:
        insight_text = [
            html.H6(f'💡 Insight untuk {provinsi_title}', className='mb-3 fw-bold'),
            html.P([
                f"🌐 Secara nasional, Indonesia mencatat total {total_kasus:,.0f} kasus COVID-19 dari seluruh provinsi. "
            ]),
            html.P([
                f"💉 Program vaksinasi nasional telah mendistribusikan {total_vaksin:,.0f} dosis vaksin "
                f"(Dosis 1: {total_vaksin_1:,.0f}, Dosis 2: {total_vaksin_2:,.0f}, Dosis 3: {total_vaksin_3:,.0f}). "
            ]),
            html.P([
                f"📊 Tingkat kesembuhan nasional mencapai {tingkat_sembuh:.2f}%, "
                f"sementara tingkat kematian tercatat {tingkat_meninggal:.2f}%. "
            ]),
            html.P([
                f"📈 Rata-rata kasus per hari secara nasional adalah {rata_kasus_perhari:.0f} kasus, "
                f"dengan puncak kasus terjadi pada bulan {bulan_tertinggi} ({kasus_tertinggi:,.0f} kasus). "
            ]),
            html.Hr(),
            html.P([
                html.Strong('Rekomendasi: '),
                f"{'Pertahankan momentum program vaksinasi dan protokol kesehatan di seluruh Indonesia.' if tingkat_sembuh > 85 else 'Tingkatkan koordinasi antar provinsi untuk meningkatkan capaian vaksinasi dan penanganan kasus.'}"
            ], className='mb-0')
        ]
    else:
        if ranking <= 5:
            ranking_status = f"termasuk dalam 5 besar provinsi dengan kasus terbanyak (peringkat #{ranking})"
            ranking_emoji = "🔴"
        elif ranking > total_provinsi - 5:
            ranking_status = f"termasuk provinsi dengan kasus terendah (peringkat #{ranking})"
            ranking_emoji = "🟢"
        else:
            ranking_status = f"berada di peringkat #{ranking} dari {total_provinsi} provinsi"
            ranking_emoji = "🟡"
        
        median_vaksin = df.groupby('Provinsi').agg({'vaksin_1': 'sum', 'vaksin_2': 'sum', 'vaksin_3': 'sum'}).sum(axis=1).median()
        if total_vaksin > median_vaksin * 3:
            vaksin_status = "sangat tinggi"
        elif total_vaksin > median_vaksin:
            vaksin_status = "cukup baik"
        else:
            vaksin_status = "perlu ditingkatkan"
        
        if tingkat_sembuh > 90:
            sembuh_status = "sangat baik (>90%)"
        elif tingkat_sembuh > 80:
            sembuh_status = "baik (>80%)"
        else:
            sembuh_status = "perlu perhatian"
        
        insight_text = [
            html.H6(f'💡 Insight untuk Provinsi {provinsi_title}', className='mb-3 fw-bold'),
            html.P([
                f"{ranking_emoji} Provinsi {provinsi_title} {ranking_status} dengan total {total_kasus:,.0f} kasus COVID-19. "
            ]),
            html.P([
                f"💉 Program vaksinasi di provinsi ini menunjukkan capaian yang {vaksin_status} dengan total {total_vaksin:,.0f} dosis yang telah diberikan "
                f"(Dosis 1: {total_vaksin_1:,.0f}, Dosis 2: {total_vaksin_2:,.0f}, Dosis 3: {total_vaksin_3:,.0f}). "
            ]),
            html.P([
                f"📊 Tingkat kesembuhan mencapai {tingkat_sembuh:.2f}% yang tergolong {sembuh_status}, "
                f"sementara tingkat kematian tercatat {tingkat_meninggal:.2f}%. "
            ]),
            html.P([
                f"📈 Rata-rata kasus per hari adalah {rata_kasus_perhari:.0f} kasus, "
                f"dengan puncak kasus terjadi pada bulan {bulan_tertinggi} ({kasus_tertinggi:,.0f} kasus). "
            ]),
            html.Hr(),
            html.P([
                html.Strong('Rekomendasi: '),
                f"{'Pertahankan program vaksinasi dan protokol kesehatan.' if tingkat_sembuh > 85 else 'Tingkatkan upaya vaksinasi dan penanganan kasus untuk meningkatkan tingkat kesembuhan.'}"
            ], className='mb-0')
        ]
    
    return fig_polar, fig_dual, fig_stacked, kpi_table, insight_text

if __name__ == '__main__':
    app.run(debug=True)