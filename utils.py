import json
import os
from pathlib import Path
import random

DATA_FILE = "bac_data.json"
MESSAGES_DIR = "messages"

def load_messages():
    """Load messages from text files"""
    messages = {}
    for level in range(4):
        file_path = Path(MESSAGES_DIR) / f"level_{level}.txt"
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                messages[level] = [line.strip() for line in f.readlines() if line.strip()]
        else:
            messages[level] = [f"Level {level} message"]
    return messages

def load_data():
    """Load BAC data from JSON file with file locking"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_SH)  # Shared lock for reading
                data = json.load(f)
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
            except (ImportError, OSError, AttributeError):
                # If locking fails (Windows, etc.), try without lock
                data = json.load(f)
            # Ensure all entries have IDs
            for i, entry in enumerate(data):
                if 'id' not in entry:
                    entry['id'] = i
            return data
    return []

def save_data(data):
    """Save BAC data to JSON file with file locking"""
    with open(DATA_FILE, 'w') as f:
        try:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)  # Exclusive lock for writing
            json.dump(data, f, indent=2)
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        except (ImportError, OSError, AttributeError):
            # If locking fails (Windows, etc.), try without lock
            json.dump(data, f, indent=2)

def get_users():
    """Get list of unique users"""
    data = load_data()
    return sorted(list(set(entry['user'] for entry in data)))

def get_level(bac_value):
    """Determine BAC level"""
    if 0.000 <= bac_value < 0.050:
        return 0
    elif 0.050 <= bac_value < 0.080:
        return 1
    elif 0.080 <= bac_value < 0.120:
        return 2
    elif 0.120 <= bac_value <= 0.250:
        return 3
    return None

def get_random_message(level, messages):
    """Get random message for a given level"""
    if level in messages and messages[level]:
        return random.choice(messages[level])
    return f"Level {level} reached."

