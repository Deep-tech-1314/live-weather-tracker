import os
import json

CONFIG_FILE = 'settings.json'

DEFAULT_CONFIG = {
    'active_city': {
        'name': 'Tokyo',
        'lat': 35.6762,
        'lon': 139.6503,
        'country': 'Japan'
    },
    'favorites': [
        {'name': 'London', 'lat': 51.5074, 'lon': -0.1278, 'country': 'United Kingdom'},
        {'name': 'New York', 'lat': 40.7128, 'lon': -74.0060, 'country': 'United States'},
        {'name': 'Sydney', 'lat': -33.8688, 'lon': 151.2093, 'country': 'Australia'}
    ],
    'is_fahrenheit': False
}

def load_config() -> dict:
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Ensure key structures exist
            config = DEFAULT_CONFIG.copy()
            config.update(data)
            return config
    except Exception as e:
        print(f"Warning: Failed to load config, returning defaults. Error: {e}")
        return DEFAULT_CONFIG.copy()

def save_config(config: dict):
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Error: Failed to save config. Error: {e}")
