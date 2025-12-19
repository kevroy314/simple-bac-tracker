import streamlit as st
import pandas as pd
from datetime import datetime
import time
from utils import load_messages, load_data, save_data, get_users, get_level, get_random_message
import os

# Page config
st.set_page_config(
    page_title="BAC Data Logging",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for New Year theme with better colors
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #1a0033 0%, #330066 50%, #1a0033 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #0d0019 0%, #1a0033 50%, #0d0019 100%);
    }
    h1, h2, h3 {
        color: #e8d5b7;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
    }
    .stSelectbox label, .stNumberInput label {
        color: #e8d5b7;
    }
    .stButton>button {
        background: linear-gradient(135deg, #8b4caf 0%, #6a1b9a 100%);
        color: #ffffff;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        font-weight: 600;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #9c5cbf 0%, #7b2cba 100%);
    }
    .stDataFrame {
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }
    .warning {
        background: linear-gradient(135deg, #d97706 0%, #b45309 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border: 2px solid #f59e0b;
    }
    .error {
        background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border: 2px solid #ef4444;
        font-weight: bold;
    }
    input[type="text"], input[type="number"] {
        color: #e8d5b7 !important;
        background-color: rgba(255, 255, 255, 0.1) !important;
    }
</style>
""", unsafe_allow_html=True)

# Load messages (cache to avoid reloading on every rerun)
@st.cache_data
def get_cached_messages():
    return load_messages()

messages = get_cached_messages()

st.title("BAC Data Logging Interface")

# Show new user message if it exists
if 'new_user_message' in st.session_state and st.session_state.new_user_message:
    st.info(f"New user added: {st.session_state.new_user_message}")
    # Clear it after showing
    del st.session_state.new_user_message

# Toast notification system - custom implementation to avoid truncation
if 'toast_message' not in st.session_state:
    st.session_state.toast_message = None
if 'toast_timestamp' not in st.session_state:
    st.session_state.toast_timestamp = 0

# Display toast if exists and not expired
current_time = time.time()
if st.session_state.toast_message:
    elapsed = current_time - st.session_state.toast_timestamp
    if elapsed < 5:
        # Generate unique ID for this toast instance
        toast_id = f"toast-{int(st.session_state.toast_timestamp)}"
        st.markdown(f"""
        <style>
            .toast-container {{
                position: fixed;
                top: 80px;
                right: 20px;
                z-index: 999999;
                max-width: 500px;
            }}
            .toast {{
                background: linear-gradient(135deg, #8b4caf 0%, #6a1b9a 100%);
                color: #ffffff;
                padding: 15px 20px;
                border-radius: 10px;
                margin-bottom: 10px;
                border: 2px solid #9c5cbf;
                box-shadow: 0 4px 12px rgba(139, 76, 175, 0.4);
                animation: slideIn 0.3s ease-out;
                transition: opacity 0.5s ease-out, transform 0.5s ease-out;
                opacity: 0.75;
                word-wrap: break-word;
                overflow-wrap: break-word;
                white-space: normal;
            }}
            @keyframes slideIn {{
                from {{
                    transform: translateX(400px);
                    opacity: 0;
                }}
                to {{
                    transform: translateX(0);
                    opacity: 0.75;
                }}
            }}
        </style>
        <div class="toast-container">
            <div class="toast" id="{toast_id}">{st.session_state.toast_message}</div>
        </div>
        <script>
            (function() {{
                var toast = document.getElementById('{toast_id}');
                if (toast) {{
                    var timerSet = false;
                    // Start fade out after 5 seconds
                    var fadeTimer = setTimeout(function() {{
                        if (toast && !timerSet) {{
                            timerSet = true;
                            toast.style.transition = 'opacity 0.5s ease-out, transform 0.5s ease-out';
                            toast.style.opacity = '0';
                            toast.style.transform = 'translateX(400px)';
                            // Remove after fade completes
                            setTimeout(function() {{ 
                                if (toast && toast.parentNode) {{
                                    toast.parentNode.removeChild(toast);
                                }}
                            }}, 500);
                        }}
                    }}, 5000);
                }}
            }})();
        </script>
        """, unsafe_allow_html=True)
    else:
        # Expired, clear it
        st.session_state.toast_message = None
        st.session_state.toast_timestamp = 0

# User selection with autocomplete
existing_users = get_users()

# Handle suggestion button click
if 'selected_suggestion' in st.session_state and st.session_state.selected_suggestion:
    selected = st.session_state.selected_suggestion
    st.session_state.selected_suggestion = None
    # Force a new widget by using a temporary key, then switching back
    # Actually, simpler: just set the value directly in session state before widget creation
    if 'user_input' not in st.session_state or st.session_state.user_input != selected:
        # Clear and set the value
        if 'user_input' in st.session_state:
            del st.session_state.user_input
        # Set it directly
        st.session_state.user_input = selected

# Get current user input
user_input = st.text_input(
    "User Name", 
    key="user_input", 
    placeholder="Type a user name or select from suggestions below..."
)

# Show autocomplete suggestions - update when user_input changes
# Note: Streamlit reruns on Enter/blur, not every keystroke, so suggestions update then
if user_input:
    user_input_lower = user_input.lower().strip()
    
    # Check for exact match first
    exact_match = None
    for u in existing_users:
        if u.lower() == user_input_lower:
            exact_match = u
            break
    
    if exact_match:
        st.success(f"User found: {exact_match}")
    else:
        # Show suggestions for partial matches (max 4 buttons)
        suggestions = [u for u in existing_users if user_input_lower in u.lower() and u.lower() != user_input_lower][:4]
        if suggestions:
            st.caption("Suggestions (click to select):")
            cols = st.columns(min(len(suggestions), 4))
            for i, suggestion in enumerate(suggestions):
                with cols[i]:
                    if st.button(suggestion, key=f"suggest_{suggestion}_{i}", width='stretch'):
                        st.session_state.selected_suggestion = suggestion
                        st.rerun()

# BAC input
bac_value = st.number_input(
    "BAC Value",
    min_value=0.0,
    max_value=0.5,
    value=0.0,
    step=0.001,
    format="%.3f",
    help="Enter BAC value between 0.000 and 0.250"
)

# Validation
if bac_value < 0:
    st.markdown('<div class="warning">Invalid: BAC cannot be negative. The laws of physics are not suggestions.</div>', unsafe_allow_html=True)
elif bac_value > 0.250:
    st.markdown('<div class="error">SEEK MEDICAL ATTENTION IMMEDIATELY. Your BAC is above 0.25%. This is not a drill. This is not a suggestion. This is your liver screaming for help.</div>', unsafe_allow_html=True)

# Log button
if st.button("Log Entry", type="primary"):
    if not user_input or not user_input.strip():
        st.error("Please enter a user name.")
    elif bac_value < 0:
        st.error("Cannot log negative BAC value.")
    elif bac_value > 0.250:
        st.error("Cannot log BAC above 0.25% - seek medical attention first.")
    else:
        # Load existing data
        data = load_data()
        
        # Check if this is a new user
        user_name = user_input.strip()
        existing_user_names = {e['user'] for e in data}
        is_new_user = user_name not in existing_user_names
        
        # Add new entry with unique ID
        max_id = max([e.get('id', 0) for e in data]) if data else -1
        entry = {
            "id": max_id + 1,
            "user": user_name,
            "bac": round(bac_value, 3),
            "timestamp": datetime.now().isoformat()
        }
        data.append(entry)
        save_data(data)
        
        # Show new user message if applicable (store in session state to persist through rerun)
        if is_new_user:
            st.session_state.new_user_message = user_name
        
        # Show toast message
        level = get_level(bac_value)
        if level is not None:
            message = get_random_message(level, messages)
            st.session_state.toast_message = message
            st.session_state.toast_timestamp = time.time()
        
        st.success(f"Entry logged for {user_name}!")
        # Small delay to show success message, then rerun
        time.sleep(0.1)
        st.rerun()

# Display data table with edit/delete
st.subheader("Logged Entries")
data = load_data()

if data:
    df = pd.DataFrame(data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp', ascending=False)
    df_display = df[['id', 'user', 'bac', 'timestamp']].copy()
    df_display['timestamp'] = df_display['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
    df_display.columns = ['ID', 'User', 'BAC', 'Timestamp']
    
    # Store original data in session state for comparison
    editor_key = "data_editor_state"
    
    if editor_key not in st.session_state:
        st.session_state[editor_key] = df_display[['ID', 'User', 'BAC']].copy()
    
    # Use Streamlit's data editor
    edited_df = st.data_editor(
        df_display[['User', 'BAC', 'Timestamp']],
        width='stretch',
        num_rows="dynamic",
        key="data_editor",
        column_config={
            "User": st.column_config.TextColumn("User"),
            "BAC": st.column_config.NumberColumn("BAC", format="%.3f", min_value=0.0, max_value=0.250),
            "Timestamp": st.column_config.TextColumn("Timestamp", disabled=True)
        }
    )
    
    # Rebuild current data with IDs
    if len(edited_df) <= len(df_display):
        current_df = df_display[['ID']].iloc[:len(edited_df)].copy()
        current_df['User'] = edited_df['User'].values
        current_df['BAC'] = edited_df['BAC'].values
        
        # Compare with stored state only if lengths differ or we detect a change
        prev_df = st.session_state[editor_key]
        
        # Check for deletions
        if len(current_df) < len(prev_df):
            remaining_ids = set(current_df['ID'].values)
            data = [e for e in data if e['id'] in remaining_ids]
            save_data(data)
            del st.session_state[editor_key]
            st.rerun()
        
        # Check for edits - only if data actually changed
        elif len(current_df) == len(prev_df):
            changed = False
            for idx in range(len(current_df)):
                if idx < len(prev_df):
                    row = current_df.iloc[idx]
                    prev_row = prev_df.iloc[idx]
                    if (row['User'] != prev_row['User'] or 
                        abs(row['BAC'] - prev_row['BAC']) > 0.0001):
                        # Update the entry
                        entry_id = row['ID']
                        for entry in data:
                            if entry['id'] == entry_id:
                                entry['user'] = row['User']
                                entry['bac'] = round(row['BAC'], 3)
                                changed = True
                                break
            if changed:
                save_data(data)
                del st.session_state[editor_key]
                st.rerun()
            else:
                # No changes, update stored state to current
                st.session_state[editor_key] = current_df.copy()
        else:
            # Update stored state
            st.session_state[editor_key] = current_df.copy()
else:
    st.info("No entries yet. Start logging data above!")
    if 'data_editor_state' in st.session_state:
        del st.session_state['data_editor_state']

# Reset data button
st.sidebar.markdown("---")
if st.sidebar.button("Reset All Data", type="secondary"):
    if os.path.exists("bac_data.json"):
        os.remove("bac_data.json")
        st.sidebar.success("Data reset!")
        st.rerun()

