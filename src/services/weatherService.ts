export interface WeatherData {
  latitude: number;
  longitude: number;
  timezone: string;
  elevation: number;
  current: {
    time: string;
    temperature: number;
    humidity: number;
    apparentTemperature: number;
    isDay: boolean;
    precipitation: number;
    weatherCode: number;
    cloudCover: number;
    pressure: number;
    windSpeed: number;
    windDirection: number;
    uvIndex: number;
  };
  hourly: {
    time: string[];
    temperature: number[];
    humidity: number[];
    apparentTemperature: number[];
    precipitationProbability: number[];
    precipitation: number[];
    weatherCode: number[];
    windSpeed: number[];
    uvIndex: number[];
    visibility: number[];
  };
  daily: {
    time: string[];
    weatherCode: number[];
    tempMax: number[];
    tempMin: number[];
    apparentTempMax: number[];
    apparentTempMin: number[];
    sunrise: string[];
    sunset: string[];
    uvIndexMax: number[];
    precipitationSum: number[];
    windSpeedMax: number[];
  };
}

export interface WeatherCondition {
  label: string;
  iconName: string;
  themeClass: string;
  bgGradient: string;
}

export function getWeatherCondition(code: number, isDay = true): WeatherCondition {
  // WMO Weather interpretation codes (WW)
  switch (code) {
    case 0:
      return {
        label: isDay ? 'Sunny' : 'Clear',
        iconName: isDay ? 'Sun' : 'Moon',
        themeClass: 'sunny',
        bgGradient: isDay 
          ? 'linear-gradient(135deg, #FF8C00 0%, #FFD700 50%, #4A90E2 100%)' // vibrant sunset/sunrise blue
          : 'linear-gradient(135deg, #0B1D3A 0%, #1A365D 50%, #0F172A 100%)', // starry night
      };
    case 1:
    case 2:
      return {
        label: 'Partly Cloudy',
        iconName: isDay ? 'CloudSun' : 'CloudMoon',
        themeClass: 'partly-cloudy',
        bgGradient: isDay
          ? 'linear-gradient(135deg, #4A90E2 0%, #76A6E4 50%, #B0C4DE 100%)'
          : 'linear-gradient(135deg, #0F172A 0%, #1E293B 60%, #334155 100%)',
      };
    case 3:
      return {
        label: 'Cloudy',
        iconName: 'Cloud',
        themeClass: 'cloudy',
        bgGradient: 'linear-gradient(135deg, #374151 0%, #4B5563 50%, #1F2937 100%)',
      };
    case 45:
    case 48:
      return {
        label: 'Foggy',
        iconName: 'CloudFog',
        themeClass: 'foggy',
        bgGradient: 'linear-gradient(135deg, #4B5563 0%, #6B7280 50%, #374151 100%)',
      };
    case 51:
    case 53:
    case 55:
      return {
        label: 'Drizzle',
        iconName: 'CloudDrizzle',
        themeClass: 'drizzle',
        bgGradient: 'linear-gradient(135deg, #2A4858 0%, #3B6F89 50%, #1A3644 100%)',
      };
    case 56:
    case 57:
    case 66:
    case 67:
      return {
        label: 'Freezing Rain',
        iconName: 'CloudSnow',
        themeClass: 'freezing-rain',
        bgGradient: 'linear-gradient(135deg, #1E3A8A 0%, #3B82F6 50%, #60A5FA 100%)',
      };
    case 61:
    case 63:
    case 65:
      return {
        label: 'Rainy',
        iconName: 'CloudRain',
        themeClass: 'rainy',
        bgGradient: 'linear-gradient(135deg, #1E293B 0%, #2E4057 50%, #0F172A 100%)',
      };
    case 71:
    case 73:
    case 75:
    case 77:
      return {
        label: 'Snowy',
        iconName: 'CloudSnow',
        themeClass: 'snowy',
        bgGradient: 'linear-gradient(135deg, #0F172A 0%, #38BDF8 60%, #E2E8F0 100%)',
      };
    case 80:
    case 81:
    case 82:
      return {
        label: 'Rain Showers',
        iconName: 'CloudRain',
        themeClass: 'showers',
        bgGradient: 'linear-gradient(135deg, #0F172A 0%, #1D4ED8 50%, #1E3A8A 100%)',
      };
    case 85:
    case 86:
      return {
        label: 'Snow Showers',
        iconName: 'CloudSnow',
        themeClass: 'snow-showers',
        bgGradient: 'linear-gradient(135deg, #0B132B 0%, #0284C7 60%, #F1F5F9 100%)',
      };
    case 95:
    case 96:
    case 99:
      return {
        label: 'Thunderstorm',
        iconName: 'CloudLightning',
        themeClass: 'thunderstorm',
        bgGradient: 'linear-gradient(135deg, #0F172A 0%, #581C87 50%, #1E1B4B 100%)',
      };
    default:
      return {
        label: 'Unknown',
        iconName: 'HelpCircle',
        themeClass: 'unknown',
        bgGradient: 'linear-gradient(135deg, #1F2937 0%, #111827 100%)',
      };
  }
}

const CACHE_PREFIX = 'weather_cache_';
const CACHE_EXPIRY_MS = 15 * 60 * 1000; // 15 minutes

interface CachedItem {
  data: WeatherData;
  timestamp: number;
}

export async function fetchWeatherData(lat: number, lon: number): Promise<WeatherData> {
  const cacheKey = `${CACHE_PREFIX}${lat.toFixed(4)}_${lon.toFixed(4)}`;
  
  // Try to load from session storage cache
  try {
    const cachedString = sessionStorage.getItem(cacheKey);
    if (cachedString) {
      const cached: CachedItem = JSON.parse(cachedString);
      if (Date.now() - cached.timestamp < CACHE_EXPIRY_MS) {
        console.log('Returning cached weather data for location:', lat, lon);
        return cached.data;
      }
    }
  } catch (e) {
    console.warn('Failed to read sessionStorage cache', e);
  }

  // Open-Meteo URL config: 30 past days, 14 forecast days (total 44 days of daily/hourly data)
  const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m&hourly=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation_probability,precipitation,weather_code,wind_speed_10m,uv_index,visibility&daily=weather_code,temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,sunrise,sunset,uv_index_max,precipitation_sum,wind_speed_10m_max&past_days=30&forecast_days=14&timezone=auto`;

  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Weather API error: ${response.statusText}`);

    const data = await response.json();

    // Map API response to our weather structure
    const weatherData: WeatherData = {
      latitude: data.latitude,
      longitude: data.longitude,
      timezone: data.timezone,
      elevation: data.elevation,
      current: {
        time: data.current.time,
        temperature: data.current.temperature_2m,
        humidity: data.current.relative_humidity_2m,
        apparentTemperature: data.current.apparent_temperature,
        isDay: data.current.is_day !== 0,
        precipitation: data.current.precipitation,
        weatherCode: data.current.weather_code,
        cloudCover: data.current.cloud_cover,
        pressure: data.current.pressure_msl,
        windSpeed: data.current.wind_speed_10m,
        windDirection: data.current.wind_direction_10m,
        // Current UV Index: Fetch from hourly forecast matching current time, or fallback to daily max
        uvIndex: fetchCurrentUVIndex(data),
      },
      hourly: {
        time: data.hourly.time,
        temperature: data.hourly.temperature_2m,
        humidity: data.hourly.relative_humidity_2m,
        apparentTemperature: data.hourly.apparent_temperature,
        precipitationProbability: data.hourly.precipitation_probability,
        precipitation: data.hourly.precipitation,
        weatherCode: data.hourly.weather_code,
        windSpeed: data.hourly.wind_speed_10m,
        uvIndex: data.hourly.uv_index,
        visibility: data.hourly.visibility,
      },
      daily: {
        time: data.daily.time,
        weatherCode: data.daily.weather_code,
        tempMax: data.daily.temperature_2m_max,
        tempMin: data.daily.temperature_2m_min,
        apparentTempMax: data.daily.apparent_temperature_max,
        apparentTempMin: data.daily.apparent_temperature_min,
        sunrise: data.daily.sunrise,
        sunset: data.daily.sunset,
        uvIndexMax: data.daily.uv_index_max,
        precipitationSum: data.daily.precipitation_sum,
        windSpeedMax: data.daily.wind_speed_10m_max,
      },
    };

    // Cache the response
    try {
      const cacheItem: CachedItem = {
        data: weatherData,
        timestamp: Date.now(),
      };
      sessionStorage.setItem(cacheKey, JSON.stringify(cacheItem));
    } catch (e) {
      console.warn('Failed to save to sessionStorage cache', e);
    }

    return weatherData;
  } catch (error) {
    console.error('Failed to fetch weather data:', error);
    throw error;
  }
}

// Helper to extract current UV Index from hourly forecast data matching current time
function fetchCurrentUVIndex(data: any): number {
  try {
    const currentTime = data.current.time; // Format: "2026-05-22T00:00"
    const times: string[] = data.hourly.time;
    
    // Find closest index matching currentTime
    let closestIndex = 0;
    let minDiff = Infinity;
    
    const targetMs = new Date(currentTime).getTime();
    for (let i = 0; i < times.length; i++) {
      const diff = Math.abs(new Date(times[i]).getTime() - targetMs);
      if (diff < minDiff) {
        minDiff = diff;
        closestIndex = i;
      }
    }
    
    const uvIndex = data.hourly.uv_index[closestIndex];
    return uvIndex !== undefined ? uvIndex : 0;
  } catch (e) {
    return 0;
  }
}

// Helper to convert Celsius to Fahrenheit
export function cToF(c: number): number {
  return (c * 9) / 5 + 32;
}

// Format display temperatures based on user unit
export function formatTemp(celsius: number, isFahrenheit: boolean): string {
  const value = isFahrenheit ? cToF(celsius) : celsius;
  return `${Math.round(value)}°${isFahrenheit ? 'F' : 'C'}`;
}
