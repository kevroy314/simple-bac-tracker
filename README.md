# BAC Tracker - New Year Edition

A dead simple data visualization app for tracking Blood Alcohol Content (BAC) with a sarcastic AI system inspired by Dungeon Crawler Carl.

## Features

- **Data Logging Interface**: Log BAC values with autocomplete user selection
- **Real-time Visualization**: Progressive updates without page reloads (separate endpoint)
- **Fill-Forward Interpolation**: Smooth linear interpolation between data points
- **Editable Table**: Edit and delete entries directly in the table
- **Sarcastic AI Messages**: Level-based toast messages with Dungeon Crawler Carl-style humor
- **New Year Theme**: Purple and gold gradient styling
- **Multiple Tabs Support**: Open logging and visualization in separate browser tabs

## Installation

1. Make sure you have Python 3.7+ installed
2. Run the setup script:

```bash
./run.sh
```

Or manually:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

The run script starts two separate Streamlit apps:

- **Data Logging**: http://localhost:8501
- **Visualization**: http://localhost:8502

You can open both in separate browser tabs without conflicts.

### Data Logging

1. Type a user name (or click a suggestion button)
2. Enter a BAC value between 0.000 and 0.250
3. Click "Log Entry"
4. View/edit entries in the table below
5. Toast messages appear in the top-right corner for 5 seconds

### Visualization

1. Open http://localhost:8502 in a browser tab
2. View all users' BAC over time with fill-forward interpolation
3. Enable auto-refresh for real-time updates (updates every 2 seconds)
4. The chart updates progressively without page reloads

## Data Storage

All data is stored in `bac_data.json`. Delete this file to reset all data, or use the "Reset All Data" button in the sidebar.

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

