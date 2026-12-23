export interface CitySuggestion {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
  country: string;
  admin1?: string; // State / Region
  country_code: string;
}

export async function searchCities(query: string): Promise<CitySuggestion[]> {
  if (!query || query.trim().length < 2) return [];

  const url = `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(
    query
  )}&count=10&language=en&format=json`;

  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error('Geocoding API error');
    
    const data = await response.json();
    if (!data.results) return [];

    return data.results.map((item: any) => ({
      id: item.id,
      name: item.name,
      latitude: item.latitude,
      longitude: item.longitude,
      country: item.country || '',
      admin1: item.admin1 || '',
      country_code: item.country_code || '',
    }));
  } catch (error) {
    console.error('Failed to fetch city suggestions:', error);
    return [];
  }
}

export async function getCityNameFromCoords(
  lat: number,
  lon: number
): Promise<{ city: string; country: string; admin1?: string }> {
  // Try BigDataCloud first (more detailed), fallback to Nominatim
  try {
    const url = `https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${lat}&longitude=${lon}&localityLanguage=en`;
    const response = await fetch(url);
    if (!response.ok) throw new Error('BigDataCloud API error');
    
    const data = await response.json();
    const city = data.city || data.locality || data.principalSubdivision || 'Unknown Location';
    const country = data.countryName || '';
    const admin1 = data.principalSubdivision || '';

    return { city, country, admin1 };
  } catch (error) {
    console.warn('BigDataCloud failed, trying Nominatim:', error);
    
    // Fallback: OpenStreetMap Nominatim (free, no API key)
    try {
      const url = `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json&zoom=10&addressdetails=1`;
      const response = await fetch(url, {
        headers: { 'Accept-Language': 'en' },
      });
      if (!response.ok) throw new Error('Nominatim API error');
      
      const data = await response.json();
      const addr = data.address || {};
      const city = addr.city || addr.town || addr.village || addr.county || addr.state || data.display_name?.split(',')[0] || 'Unknown';
      const country = addr.country || '';
      const admin1 = addr.state || '';

      return { city, country, admin1 };
    } catch (nominatimError) {
      console.error('Both reverse geocoding services failed:', nominatimError);
      return { city: 'Unknown Location', country: '' };
    }
  }
}

export function getCurrentLocation(): Promise<GeolocationPosition> {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error('Geolocation is not supported by your browser'));
      return;
    }

    navigator.geolocation.getCurrentPosition(resolve, reject, {
      enableHighAccuracy: true,
      timeout: 8000,
      maximumAge: 0,
    });
  });
}
