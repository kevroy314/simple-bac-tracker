#!/bin/bash

# BAC Tracker - New Year Edition
# Run script for the data visualization app

echo "Starting BAC Tracker - New Year Edition..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update requirements
echo "Installing requirements..."
pip install -q -r requirements.txt

# Kill any existing servers on these ports
echo "Checking for existing servers on ports 8501 and 8502..."
for port in 8501 8502; do
    # Find process using the port
    pid=$(lsof -ti:$port 2>/dev/null || fuser $port/tcp 2>/dev/null | awk '{print $1}' || echo "")
    if [ ! -z "$pid" ]; then
        echo "Killing process $pid on port $port..."
        kill -9 $pid 2>/dev/null || true
        sleep 0.5
    fi
done

# Run both Streamlit apps on different ports
echo ""
echo "Launching apps..."
echo "Data Logging: http://localhost:8501"
echo "Visualization: http://localhost:8502"
echo "Press Ctrl+C to stop the servers."
echo ""

# Run both apps in background, suppressing Streamlit's default output
# Filter out Streamlit startup messages and usage stats
streamlit run logging_app.py --server.port 8501 --server.headless true 2>&1 | \
    grep -vE "(Collecting usage statistics|You can now view|Local URL:|Network URL:|External URL:)" | \
    grep -v "^$" &
LOGGING_PID=$!

python visualization_dash.py 2>&1 | grep -vE "(Running on|Dash is running|POST /_dash-update-component|GET /_dash-component-suites|GET /_dash-layout|GET /_dash-dependencies)" &
VIZ_PID=$!

# Wait for both processes
wait $LOGGING_PID $VIZ_PID

