# BAC Tracker - New Year Edition

A dead simple data visualization app for tracking Blood Alcohol Content (BAC) with a sarcastic AI system inspired by Dungeon Crawler Carl.

## Features

- **Data Logging Interface**: Log BAC values with autocomplete user selection (Streamlit)
- **Real-time Visualization**: Auto-updating chart without page reloads (Dash)
- **Fill-Forward Interpolation**: Smooth linear interpolation between data points
- **Editable Table**: Edit and delete entries directly in the table
- **Sarcastic AI Messages**: Level-based toast messages with Dungeon Crawler Carl-style humor
- **New Year Theme**: Purple gradient styling with white text
- **Multiple Tabs Support**: Open logging and visualization in separate browser tabs
- **Auto-cleanup**: Run script automatically kills orphaned servers on startup

## Installation

1. Make sure you have Python 3.7+ installed
2. Run the setup script:

```bash
./run.sh
```

The script will:
- Create a virtual environment if needed
- Install all dependencies
- Kill any existing servers on ports 8501 and 8502
- Start both servers

Or manually:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run logging_app.py --server.port 8501
python visualization_dash.py
```

## Usage

The run script starts two separate servers:

- **Data Logging (Streamlit)**: http://localhost:8501
- **Visualization (Dash)**: http://localhost:8502

You can open both in separate browser tabs without conflicts.

### Data Logging

1. Type a user name (suggestions appear as you type, max 4 buttons)
2. Click a suggestion button to auto-fill, or type a new user name
3. Enter a BAC value between 0.000 and 0.250
4. Click "Log Entry"
5. View/edit entries in the table below
6. Toast messages appear in the top-right corner and auto-dismiss after 5 seconds
7. "New user added" message appears when logging a new user

### Visualization

1. Open http://localhost:8502 in a browser tab
2. View all users' BAC over time with fill-forward interpolation
3. Chart automatically updates every 2 seconds when new data is added
4. No page reloads - updates happen progressively
5. Hover over data points to see detailed information

## Data Storage

All data is stored in `bac_data.json`. Delete this file to reset all data, or use the "Reset All Data" button in the sidebar of the logging interface.

## Message Files

Funny messages are stored in `messages/level_0.txt` through `messages/level_3.txt`. You can edit these files to customize the AI's responses. Messages use Dungeon Crawler Carl formatting:
- "NEW Achievement!" for achievements
- "System Message:" for system notifications

## BAC Levels

- **Level 0**: 0.000 - 0.050 (Minimal impairment)
- **Level 1**: 0.050 - 0.080 (Moderate impairment)
- **Level 2**: 0.080 - 0.120 (Significant impairment)
- **Level 3**: 0.120 - 0.250 (Very significant impairment)

## Requirements

- streamlit >= 1.28.0
- pandas >= 2.0.0
- plotly >= 5.17.0
- dash >= 2.14.0

## Architecture

- **logging_app.py**: Streamlit app for data entry (port 8501)
- **visualization_dash.py**: Dash app for real-time visualization (port 8502)
- **utils.py**: Shared utilities for data loading/saving and message handling
- **run.sh**: Startup script that manages both servers

