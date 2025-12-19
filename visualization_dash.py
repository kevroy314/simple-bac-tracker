from dash import Dash, dcc, html, Input, Output
import pandas as pd
import plotly.graph_objects as go
import time
import os
import re
from utils import DATA_FILE, load_data
import warnings

# Suppress FutureWarnings
warnings.filterwarnings('ignore', category=FutureWarning, message='.*DataFrame.interpolate with object dtype.*')

# Create Dash app
app = Dash(__name__)

# Custom CSS for New Year theme
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>BAC Visualization</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                background: linear-gradient(135deg, #0d0019 0%, #1a0033 50%, #0d0019 100%);
                color: #ffffff;
                margin: 0;
                padding: 20px;
                font-family: "Source Sans Pro", sans-serif;
            }
            h1 {
                color: #ffffff;
                text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
                font-family: "Source Sans Pro", sans-serif;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

def create_figure():
    """Create the Plotly figure with current data"""
    data = load_data()
    
    if not data:
        fig = go.Figure()
        fig.add_annotation(
            text="No data to visualize yet. Go to Data Logging to add entries!",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color='#ffffff', family='Source Sans Pro, sans-serif')
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=600
        )
        return fig
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    
    # Get unique users
    users = df['user'].unique()
    
    # Create figure
    fig = go.Figure()
    
    # Use standard categorical colormap (Plotly default)
    # This gives us nice distinct colors
    import plotly.express as px
    colors = px.colors.qualitative.Set3
    
    for i, user in enumerate(users):
        user_data = df[df['user'] == user].copy()
        user_data = user_data.sort_values('timestamp')
        
        # Create fill-forward data (linear interpolation)
        if len(user_data) > 1:
            user_data = user_data.set_index('timestamp')
            user_data = user_data.infer_objects(copy=False)
            user_data_interp = user_data.resample('1min').interpolate(method='linear')
            last_actual_time = user_data.index[-1]
            user_data_interp = user_data_interp[user_data_interp.index <= last_actual_time]
            user_data_combined = pd.concat([user_data_interp, user_data]).drop_duplicates().sort_index()
            user_data = user_data_combined.reset_index()
        else:
            user_data = user_data.reset_index()
        
        # Convert color to rgba for fill
        color = colors[i % len(colors)]
        # Handle different color formats (hex, rgb, rgba)
        if color.startswith('#'):
            # Hex color like #8b4caf
            color_rgb = tuple(int(color[j:j+2], 16) for j in (1, 3, 5))
        elif color.startswith('rgb'):
            # RGB color like rgb(141, 211, 199) or rgba(141, 211, 199, 0.5)
            rgb_values = re.findall(r'\d+', color)
            color_rgb = tuple(int(v) for v in rgb_values[:3])
        else:
            # Default to a fallback color
            color_rgb = (139, 76, 175)  # Purple fallback
        fill_color = f"rgba({color_rgb[0]}, {color_rgb[1]}, {color_rgb[2]}, 0.2)"
        
        fig.add_trace(go.Scatter(
            x=user_data['timestamp'],
            y=user_data['bac'],
            mode='lines+markers',
            name=user,
            line=dict(color=colors[i % len(colors)], width=3),
            marker=dict(size=8, color=colors[i % len(colors)]),
            fill='tozeroy',
            fillcolor=fill_color,
            hovertemplate='<b>%{fullData.name}</b><br>Time: %{x}<br>BAC: %{y:.3f}%<extra></extra>'
        ))
    
    fig.update_layout(
        title={
            'text': 'BAC Over Time - New Year Edition',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 24, 'color': '#ffffff', 'family': 'Source Sans Pro, sans-serif'}
        },
        xaxis_title='Time',
        yaxis_title='BAC (%)',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#ffffff', family='Source Sans Pro, sans-serif'),
        xaxis=dict(gridcolor='rgba(255, 255, 255, 0.2)'),
        yaxis=dict(gridcolor='rgba(255, 255, 255, 0.2)'),
        hovermode='x unified',
        hoverlabel=dict(
            bgcolor='rgba(26, 0, 51, 0.5)',
            bordercolor='#8b4caf',
            font=dict(color='#ffffff', size=12, family='Source Sans Pro, sans-serif')
        ),
        legend=dict(
            bgcolor='rgba(0,0,0,0.5)',
            bordercolor='#8b4caf',
            borderwidth=1,
            font=dict(color='#ffffff', family='Source Sans Pro, sans-serif')
        ),
        height=600
    )
    
    # Add level zones
    fig.add_hrect(y0=0.000, y1=0.050, fillcolor="green", opacity=0.1, layer="below", line_width=0)
    fig.add_hrect(y0=0.050, y1=0.080, fillcolor="yellow", opacity=0.1, layer="below", line_width=0)
    fig.add_hrect(y0=0.080, y1=0.120, fillcolor="orange", opacity=0.1, layer="below", line_width=0)
    fig.add_hrect(y0=0.120, y1=0.250, fillcolor="red", opacity=0.1, layer="below", line_width=0)
    
    return fig

# App layout
app.layout = html.Div([
    html.H1("BAC Visualization", style={'color': '#ffffff', 'text-align': 'center', 'font-family': '"Source Sans Pro", sans-serif'}),
    dcc.Graph(id='bac-chart', figure=create_figure()),
    dcc.Interval(
        id='interval-component',
        interval=2*1000,  # Update every 2 seconds
        n_intervals=0
    )
])

# Callback to update chart
@app.callback(
    Output('bac-chart', 'figure'),
    Input('interval-component', 'n_intervals')
)
def update_chart(n):
    return create_figure()

if __name__ == '__main__':
    import logging
    # Suppress Dash's HTTP logs
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    logging.getLogger('dash').setLevel(logging.ERROR)
    app.run(debug=False, port=8502, host='0.0.0.0')

