import requests
from typing import List

def search_cities(query: str) -> List[dict]:
    if not query or len(query.strip()) < 2:
        return []
    
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        'name': query,
        'count': 10,
        'language': 'en',
        'format': 'json'
    }
    
    try:
        response = requests.get(url, params=params, timeout=5)
        if response.status_code != 200:
            return []
        
        data = response.json()
        results = data.get('results', [])
        if not results:
            return []
        
        suggestions = []
        for item in results:
            suggestions.append({
                'id': item.get('id', 0),
                'name': item.get('name', ''),
                'latitude': item.get('latitude', 0.0),
                'longitude': item.get('longitude', 0.0),
                'country': item.get('country', ''),
                'admin1': item.get('admin1', ''),
                'country_code': item.get('country_code', '')
            })
        return suggestions
    except Exception as e:
        print(f"Error in search_cities: {e}")
        return []

def get_city_name_from_coords(lat: float, lon: float) -> dict:
    url = f"https://api.bigdatacloud.net/data/reverse-geocode-client"
    params = {
        'latitude': lat,
        'longitude': lon,
        'localityLanguage': 'en'
    }
    
    try:
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            city = data.get('city') or data.get('locality') or data.get('principalSubdivision') or 'Unknown Location'
            country = data.get('countryName', '')
            admin1 = data.get('principalSubdivision', '')
            return {'city': city, 'country': country, 'admin1': admin1}
    except Exception as e:
        print(f"Error in reverse geocoding: {e}")
        
    return {'city': 'Detected Location', 'country': '', 'admin1': ''}

def get_ip_location() -> dict:
    """
    Detect user's location via IP geolocation.
    Returns a dict with 'city', 'lat', 'lon', 'country' or raises an exception.
    """
    url = "https://ipapi.co/json/"
    try:
        # User agent is often good practice to include
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            lat = data.get('latitude')
            lon = data.get('longitude')
            city = data.get('city', 'Unknown')
            country = data.get('country_name', '')
            
            if lat is not None and lon is not None:
                return {
                    'name': city,
                    'lat': float(lat),
                    'lon': float(lon),
                    'country': country
                }
    except Exception as e:
        print(f"Error in IP location: {e}")
        
    raise Exception("Could not auto-detect location via IP. Please search manually.")
