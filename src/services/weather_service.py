import time
import requests
from typing import Tuple

# Simple in-memory cache
# Key: "lat_lon" -> Value: (weather_data_dict, fetch_time)
_weather_cache: dict[str, Tuple[dict, float]] = {}
CACHE_DURATION = 15 * 60  # 15 minutes in seconds

def get_weather_condition(code: int, is_day: bool = True) -> dict:
    """
    WW Weather interpretation codes (WMO)
    Returns: {
        'label': str,
        'theme_class': str,
        'icon': str,
        'gradient': list of QColor components or hex values
    }
    """
    # Gradients defined as (Color1_Hex, Color2_Hex, Color3_Hex)
    if code == 0:
        return {
            'label': 'Sunny' if is_day else 'Clear',
            'theme_class': 'sunny',
            'icon': '☀️' if is_day else '🌙',
            'gradient': ['#FF8C00', '#FFD700', '#2E7AD1'] if is_day else ['#0B1D3A', '#1A365D', '#0F172A']
        }
    elif code in (1, 2):
        return {
            'label': 'Partly Cloudy',
            'theme_class': 'partly-cloudy',
            'icon': '⛅' if is_day else '☁️',
            'gradient': ['#4A90E2', '#76A6E4', '#B0C4DE'] if is_day else ['#0F172A', '#1E293B', '#334155']
        }
    elif code == 3:
        return {
            'label': 'Cloudy',
            'theme_class': 'cloudy',
            'icon': '☁️',
            'gradient': ['#374151', '#4B5563', '#1F2937']
        }
    elif code in (45, 48):
        return {
            'label': 'Foggy',
            'theme_class': 'foggy',
            'icon': '🌫️',
            'gradient': ['#4B5563', '#6B7280', '#374151']
        }
    elif code in (51, 53, 55):
        return {
            'label': 'Drizzle',
            'theme_class': 'drizzle',
            'icon': '🌧️',
            'gradient': ['#2A4858', '#3B6F89', '#1A3644']
        }
    elif code in (56, 57, 66, 67):
        return {
            'label': 'Freezing Rain',
            'theme_class': 'freezing-rain',
            'icon': '❄️',
            'gradient': ['#1E3A8A', '#3B82F6', '#60A5FA']
        }
    elif code in (61, 63, 65):
        return {
            'label': 'Rainy',
            'theme_class': 'rainy',
            'icon': '🌧️',
            'gradient': ['#1E293B', '#2E4057', '#0F172A']
        }
    elif code in (71, 73, 75, 77):
        return {
            'label': 'Snowy',
            'theme_class': 'snowy',
            'icon': '❄️',
            'gradient': ['#0F172A', '#38BDF8', '#E2E8F0']
        }
    elif code in (80, 81, 82):
        return {
            'label': 'Rain Showers',
            'theme_class': 'showers',
            'icon': '🌦️',
            'gradient': ['#0F172A', '#1D4ED8', '#1E3A8A']
        }
    elif code in (85, 86):
        return {
            'label': 'Snow Showers',
            'theme_class': 'snow-showers',
            'icon': '❄️',
            'gradient': ['#0B132B', '#0284C7', '#F1F5F9']
        }
    elif code in (95, 96, 99):
        return {
            'label': 'Thunderstorm',
            'theme_class': 'thunderstorm',
            'icon': '🌩️',
            'gradient': ['#0F172A', '#581C87', '#1E1B4B']
        }
    else:
        return {
            'label': 'Unknown',
            'theme_class': 'unknown',
            'icon': '❓',
            'gradient': ['#1F2937', '#111827']
        }

def fetch_weather_data(lat: float, lon: float) -> dict:
    cache_key = f"{lat:.4f}_{lon:.4f}"
    
    # Check cache
    if cache_key in _weather_cache:
        data, fetch_time = _weather_cache[cache_key]
        if time.time() - fetch_time < CACHE_DURATION:
            print(f"Returning cached weather data for: {cache_key}")
            return data

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        'latitude': lat,
        'longitude': lon,
        'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m',
        'hourly': 'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation_probability,precipitation,weather_code,wind_speed_10m,uv_index,visibility',
        'daily': 'weather_code,temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,sunrise,sunset,uv_index_max,precipitation_sum,wind_speed_10m_max',
        'past_days': 30,
        'forecast_days': 14,
        'timezone': 'auto'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code != 200:
            raise Exception(f"Weather API error code {response.status_code}: {response.text}")
        
        data = response.json()
        
        # Structure the response cleanly
        weather_data = {
            'latitude': data['latitude'],
            'longitude': data['longitude'],
            'timezone': data['timezone'],
            'elevation': data['elevation'],
            'current': {
                'time': data['current']['time'],
                'temperature': data['current']['temperature_2m'],
                'humidity': data['current']['relative_humidity_2m'],
                'apparent_temperature': data['current']['apparent_temperature'],
                'is_day': bool(data['current']['is_day']),
                'precipitation': data['current']['precipitation'],
                'weather_code': data['current']['weather_code'],
                'cloud_cover': data['current']['cloud_cover'],
                'pressure': data['current']['pressure_msl'],
                'wind_speed': data['current']['wind_speed_10m'],
                'wind_direction': data['current']['wind_direction_10m'],
                'uv_index': _extract_current_uv(data)
            },
            'hourly': {
                'time': data['hourly']['time'],
                'temperature': data['hourly']['temperature_2m'],
                'humidity': data['hourly']['relative_humidity_2m'],
                'apparent_temperature': data['hourly']['apparent_temperature'],
                'precipitation_probability': data['hourly']['precipitation_probability'],
                'precipitation': data['hourly']['precipitation'],
                'weather_code': data['hourly']['weather_code'],
                'wind_speed': data['hourly']['wind_speed_10m'],
                'uv_index': data['hourly']['uv_index'],
                'visibility': data['hourly']['visibility']
            },
            'daily': {
                'time': data['daily']['time'],
                'weather_code': data['daily']['weather_code'],
                'temp_max': data['daily']['temperature_2m_max'],
                'temp_min': data['daily']['temperature_2m_min'],
                'apparent_temp_max': data['daily']['apparent_temperature_max'],
                'apparent_temp_min': data['daily']['apparent_temperature_min'],
                'sunrise': data['daily']['sunrise'],
                'sunset': data['daily']['sunset'],
                'uv_index_max': data['daily']['uv_index_max'],
                'precipitation_sum': data['daily']['precipitation_sum'],
                'wind_speed_max': data['daily']['wind_speed_10m_max']
            }
        }
        
        # Save cache
        _weather_cache[cache_key] = (weather_data, time.time())
        return weather_data
        
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        raise e

def _extract_current_uv(data: dict) -> float:
    try:
        current_time = data['current']['time']
        hourly_times = data['hourly']['time']
        
        # Search the closest hour index
        closest_index = 0
        min_diff = float('inf')
        
        # Standard time string: "2026-05-22T00:00" -> parsing
        target_struct = time.strptime(current_time, "%Y-%m-%dT%H:%M")
        target_seconds = time.mktime(target_struct)
        
        for i, t_str in enumerate(hourly_times):
            t_struct = time.strptime(t_str, "%Y-%m-%dT%H:%M")
            t_seconds = time.mktime(t_struct)
            diff = abs(t_seconds - target_seconds)
            if diff < min_diff:
                min_diff = diff
                closest_index = i
                
        uv = data['hourly']['uv_index'][closest_index]
        return float(uv) if uv is not None else 0.0
    except Exception:
        return 0.0

def c_to_f(c: float) -> float:
    return (c * 9) / 5 + 32

def format_temp(celsius: float, is_fahrenheit: bool) -> str:
    value = c_to_f(celsius) if is_fahrenheit else celsius
    unit = 'F' if is_fahrenheit else 'C'
    return f"{round(value)}°{unit}"
