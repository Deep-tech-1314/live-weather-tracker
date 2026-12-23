import { useEffect, useState, useCallback } from 'react';
import { 
  CloudSun, Droplets, Wind, Compass, Sun, Eye, 
  Gauge, CloudRain, ShieldAlert, Thermometer,
  PanelLeftClose, PanelLeftOpen, MapPin
} from 'lucide-react';
import { fetchWeatherData } from './services/weatherService';
import type { WeatherData } from './services/weatherService';
import { getCityNameFromCoords } from './services/locationService';
import { useLocalStorage } from './hooks/useLocalStorage';
import { DynamicBackground } from './components/DynamicBackground';
import { SearchBar } from './components/SearchBar';
import { CurrentWeather } from './components/CurrentWeather';
import { MetricCard } from './components/MetricCard';
import { HourlyForecast } from './components/HourlyForecast';
import { DailyForecast } from './components/DailyForecast';
import { HistoricalTrends } from './components/HistoricalTrends';
import { FavoritesList } from './components/FavoritesList';
import { WeatherMap } from './components/WeatherMap';
import type { FavoriteLocation } from './components/FavoritesList';

// Starter cities for favorites
const STARTER_FAVORITES: FavoriteLocation[] = [
  { name: 'London', lat: 51.5074, lon: -0.1278, country: 'United Kingdom' },
  { name: 'New York', lat: 40.7128, lon: -74.0060, country: 'United States' },
  { name: 'Sydney', lat: -33.8688, lon: 151.2093, country: 'Australia' },
];

const DEFAULT_CITY = {
  name: 'Tokyo',
  lat: 35.6762,
  lon: 139.6503,
  country: 'Japan',
};

function App() {
  const [activeCity, setActiveCity] = useLocalStorage<{
    name: string;
    lat: number;
    lon: number;
    country: string;
  }>('weather_active_city', DEFAULT_CITY);

  const [favorites, setFavorites] = useLocalStorage<FavoriteLocation[]>(
    'weather_favorites',
    STARTER_FAVORITES
  );

  const [isFahrenheit, setIsFahrenheit] = useLocalStorage<boolean>(
    'weather_temp_unit',
    false
  );

  const [weatherData, setWeatherData] = useState<WeatherData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [panelOpen, setPanelOpen] = useState<boolean>(true);
  const [mapCenter, setMapCenter] = useState<[number, number]>([activeCity.lat, activeCity.lon]);
  const [mapZoom] = useState<number>(6);
  const [hasSelectedLocation, setHasSelectedLocation] = useState<boolean>(true);
  const [panelWidth, setPanelWidth] = useState<number>(420);

  const handleDragResizer = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    const startX = e.clientX;
    const startWidth = panelWidth;

    const doDrag = (dragEvent: MouseEvent) => {
      const newWidth = Math.max(300, Math.min(800, startWidth + dragEvent.clientX - startX));
      setPanelWidth(newWidth);
    };

    const stopDrag = () => {
      document.removeEventListener('mousemove', doDrag);
      document.removeEventListener('mouseup', stopDrag);
    };

    document.addEventListener('mousemove', doDrag);
    document.addEventListener('mouseup', stopDrag);
  }, [panelWidth]);

  // Load weather data whenever the activeCity changes
  useEffect(() => {
    let active = true;

    async function loadData() {
      setLoading(true);
      setError(null);
      try {
        const data = await fetchWeatherData(activeCity.lat, activeCity.lon);
        if (active) {
          setWeatherData(data);
        }
      } catch (err: any) {
        if (active) {
          setError(
            err.message || 'Failed to fetch weather data. Please check your network or try again.'
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadData();

    return () => {
      active = false;
    };
  }, [activeCity]);

  const handleSelectCity = useCallback((city: { name: string; lat: number; lon: number; country: string }) => {
    setActiveCity(city);
    setMapCenter([city.lat, city.lon]);
    setPanelOpen(true);
    setHasSelectedLocation(true);
  }, [setActiveCity]);

  // Handle map click — reverse geocode and fetch weather
  const handleMapClick = useCallback(async (lat: number, lon: number) => {
    setHasSelectedLocation(true);
    setPanelOpen(true);
    setMapCenter([lat, lon]);
    
    // Set temporary city while we reverse geocode
    setActiveCity({
      name: 'Loading...',
      lat,
      lon,
      country: '',
    });

    try {
      const { city, country } = await getCityNameFromCoords(lat, lon);
      setActiveCity({
        name: city,
        lat,
        lon,
        country,
      });
    } catch (e) {
      setActiveCity({
        name: `${lat.toFixed(2)}°, ${lon.toFixed(2)}°`,
        lat,
        lon,
        country: 'Unknown',
      });
    }
  }, [setActiveCity]);

  const handleToggleFavorite = () => {
    const exists = favorites.some(
      (f) => f.lat.toFixed(4) === activeCity.lat.toFixed(4) && f.lon.toFixed(4) === activeCity.lon.toFixed(4)
    );

    if (exists) {
      setFavorites((prev) =>
        prev.filter(
          (f) => !(f.lat.toFixed(4) === activeCity.lat.toFixed(4) && f.lon.toFixed(4) === activeCity.lon.toFixed(4))
        )
      );
    } else {
      const newFav: FavoriteLocation = {
        name: activeCity.name,
        lat: activeCity.lat,
        lon: activeCity.lon,
        country: activeCity.country,
      };
      setFavorites((prev) => [...prev, newFav]);
    }
  };

  const handleRemoveFavorite = (loc: FavoriteLocation) => {
    setFavorites((prev) =>
      prev.filter(
        (f) => !(f.lat.toFixed(4) === loc.lat.toFixed(4) && f.lon.toFixed(4) === loc.lon.toFixed(4))
      )
    );
  };

  const handleSelectFavorite = useCallback((fav: FavoriteLocation) => {
    handleSelectCity({
      name: fav.name,
      lat: fav.lat,
      lon: fav.lon,
      country: fav.country,
    });
  }, [handleSelectCity]);

  const isFavorite = favorites.some(
    (f) => f.lat.toFixed(4) === activeCity.lat.toFixed(4) && f.lon.toFixed(4) === activeCity.lon.toFixed(4)
  );

  // UV Index helper
  const getUVScale = (uv: number): { label: string; color: string } => {
    if (uv <= 2) return { label: 'Low (Safe)', color: '#00e676' };
    if (uv <= 5) return { label: 'Moderate', color: '#ffb830' };
    if (uv <= 7) return { label: 'High (Need Sunscreen)', color: '#ff6b6b' };
    return { label: 'Very High (Caution)', color: '#ff2d95' };
  };

  // Pressure helper
  const getPressureScale = (hPa: number): string => {
    if (hPa < 1009) return 'Low Pressure (Stormy)';
    if (hPa > 1020) return 'High Pressure (Settled)';
    return 'Normal (Standard Atmosphere)';
  };

  return (
    <div className="app-container" style={{ '--panel-width': `${panelWidth}px` } as React.CSSProperties}>
      {/* 1. Full-screen 3D Globe or 2D Map */}
      <div className="map-viewport">
        <WeatherMap
          center={mapCenter}
          zoom={mapZoom}
          onMapClick={handleMapClick}
          selectedLocation={hasSelectedLocation ? { lat: activeCity.lat, lon: activeCity.lon } : null}
          favorites={favorites}
          onSelectFavorite={handleSelectFavorite}
          panelOpen={panelOpen}
        />
      </div>

      {/* 2. Floating Header */}
      <header className="app-header">
        <div className="app-logo-area">
          <h1 className="app-title-logo">
            <CloudSun size={26} strokeWidth={2.5} className="floating-animation" />
            AeroTrack
          </h1>
        </div>

        <div className="header-center">
          <SearchBar onSelectCity={handleSelectCity} />
        </div>

        <div className="header-controls">
          <button
            type="button"
            className={`panel-toggle-btn ${panelOpen ? 'active' : ''}`}
            onClick={() => setPanelOpen(!panelOpen)}
            title={panelOpen ? 'Hide Weather Panel' : 'Show Weather Panel'}
          >
            {panelOpen ? <PanelLeftClose size={20} /> : <PanelLeftOpen size={20} />}
          </button>
        </div>
      </header>

      {/* 3. Sliding Weather Panel */}
      <aside className={`weather-panel ${panelOpen ? '' : 'collapsed'}`}>
        {/* Dynamic background behind the panel */}
        {weatherData && (
          <DynamicBackground
            weatherCode={weatherData.current.weatherCode}
            isDay={weatherData.current.isDay}
          />
        )}

        <div className="panel-content">
          {!hasSelectedLocation ? (
            <div className="map-prompt">
              <MapPin size={48} className="map-prompt-icon" />
              <h2>Explore Weather Worldwide</h2>
              <p>Click anywhere on the map or search for a city to see live weather conditions</p>
            </div>
          ) : loading ? (
            <div className="loading-viewport">
              <Thermometer size={40} className="spinner-large animate-pulse-slow" />
              <h2>Syncing atmosphere...</h2>
            </div>
          ) : error ? (
            <div className="error-viewport glass-panel">
              <ShieldAlert size={36} color="#ff6b6b" />
              <h2>Sync Interrupted</h2>
              <p>{error}</p>
              <button type="button" className="btn-retry" onClick={() => setActiveCity({ ...activeCity })}>
                Retry
              </button>
            </div>
          ) : weatherData ? (
            <>
              {/* Current Weather */}
              <CurrentWeather
                data={weatherData}
                cityName={activeCity.name}
                country={activeCity.country}
                isFahrenheit={isFahrenheit}
                onToggleUnit={() => setIsFahrenheit(!isFahrenheit)}
                isFavorite={isFavorite}
                onToggleFavorite={handleToggleFavorite}
              />

              {/* Metrics Grid */}
              <div className="metrics-grid-layout">
                <MetricCard
                  icon={<Sun size={16} />}
                  title="UV Index"
                  value={weatherData.current.uvIndex.toFixed(1)}
                  subtext={getUVScale(weatherData.current.uvIndex).label}
                  progress={(weatherData.current.uvIndex / 12) * 100}
                  progressColor={getUVScale(weatherData.current.uvIndex).color}
                />
                <MetricCard
                  icon={<Wind size={16} />}
                  title="Wind"
                  value={`${Math.round(weatherData.current.windSpeed)} km/h`}
                  subtext={`Direction: ${weatherData.current.windDirection}°`}
                >
                  <div className="wind-compass-wrapper">
                    <div className="wind-compass-circle">
                      <Compass
                        size={12}
                        className="compass-dir-arrow"
                        style={{ transform: `rotate(${weatherData.current.windDirection}deg)` }}
                      />
                    </div>
                    <span>Angle</span>
                  </div>
                </MetricCard>
                <MetricCard
                  icon={<Droplets size={16} />}
                  title="Humidity"
                  value={`${weatherData.current.humidity}%`}
                  subtext="Relative moisture"
                  progress={weatherData.current.humidity}
                  progressColor="#00f5ff"
                />
                <MetricCard
                  icon={<CloudRain size={16} />}
                  title="Precip"
                  value={`${weatherData.current.precipitation} mm`}
                  subtext="Total today"
                  progress={(weatherData.current.precipitation / 10) * 100}
                  progressColor="#4dabf7"
                />
                <MetricCard
                  icon={<Gauge size={16} />}
                  title="Pressure"
                  value={`${Math.round(weatherData.current.pressure)} hPa`}
                  subtext={getPressureScale(weatherData.current.pressure)}
                />
                <MetricCard
                  icon={<Eye size={16} />}
                  title="Visibility"
                  value={`${(weatherData.hourly.visibility[0] / 1000).toFixed(1)} km`}
                  subtext={
                    weatherData.hourly.visibility[0] >= 10000 
                      ? 'Perfect clarity' 
                      : 'Reduced/misty'
                  }
                  progress={(weatherData.hourly.visibility[0] / 24000) * 100}
                  progressColor="#00e676"
                />
              </div>

              {/* Hourly Forecast */}
              <HourlyForecast data={weatherData} isFahrenheit={isFahrenheit} />

              {/* Historical Trends */}
              <HistoricalTrends data={weatherData} isFahrenheit={isFahrenheit} />

              {/* Daily Forecast */}
              <DailyForecast data={weatherData} isFahrenheit={isFahrenheit} />

              {/* Favorites */}
              <FavoritesList
                favorites={favorites}
                onSelectFavorite={handleSelectFavorite}
                onRemoveFavorite={handleRemoveFavorite}
                isFahrenheit={isFahrenheit}
              />
            </>
          ) : null}
        </div>
      </aside>

      {/* Panel Resizer Handle */}
      {panelOpen && (
        <div 
          className="panel-resizer" 
          style={{ left: `${panelWidth - 6}px` }}
          onMouseDown={handleDragResizer} 
        />
      )}
    </div>
  );
}

export default App;
