import React, { useEffect, useState } from 'react';
import { Star, X, MapPin, Loader2 } from 'lucide-react';
import { fetchWeatherData, formatTemp, getWeatherCondition } from '../services/weatherService';
import { WeatherIcon } from './CurrentWeather';

export interface FavoriteLocation {
  name: string;
  lat: number;
  lon: number;
  country: string;
}

interface FavoritesListProps {
  favorites: FavoriteLocation[];
  onSelectFavorite: (loc: FavoriteLocation) => void;
  onRemoveFavorite: (loc: FavoriteLocation) => void;
  isFahrenheit: boolean;
}

interface FavoriteWithWeather extends FavoriteLocation {
  temp?: number;
  weatherCode?: number;
  isDay?: boolean;
  loading?: boolean;
}

export const FavoritesList: React.FC<FavoritesListProps> = ({
  favorites,
  onSelectFavorite,
  onRemoveFavorite,
  isFahrenheit,
}) => {
  const [favsData, setFavsData] = useState<FavoriteWithWeather[]>([]);

  // Periodically fetch weather for favorites to show live quick metrics!
  useEffect(() => {
    let active = true;

    async function loadFavsWeather() {
      // Initialize favorites list with loading state
      const initial = favorites.map(f => ({ ...f, loading: true }));
      if (active) setFavsData(initial);

      const promises = favorites.map(async (fav) => {
        try {
          const w = await fetchWeatherData(fav.lat, fav.lon);
          return {
            ...fav,
            temp: w.current.temperature,
            weatherCode: w.current.weatherCode,
            isDay: w.current.isDay,
            loading: false,
          };
        } catch (e) {
          console.warn(`Failed to prefetch weather for favorite ${fav.name}`, e);
          return { ...fav, loading: false };
        }
      });

      const results = await Promise.all(promises);
      if (active) setFavsData(results);
    }

    if (favorites.length > 0) {
      loadFavsWeather();
    } else {
      setFavsData([]);
    }

    return () => {
      active = false;
    };
  }, [favorites]);

  if (favorites.length === 0) {
    return (
      <div className="favorites-empty glass-panel animate-fade-in">
        <Star className="star-empty-icon" size={24} />
        <span className="empty-text">No favorite locations yet. Click the heart icon on a city to save it for quick access!</span>
      </div>
    );
  }

  return (
    <div className="favorites-container animate-fade-in">
      <div className="favorites-header">
        <Star size={16} fill="var(--glow-color)" stroke="var(--glow-color)" />
        <h4 className="favorites-title">Favorite Locations</h4>
      </div>
      
      <div className="favorites-grid">
        {favsData.map((fav, index) => {
          const condition = fav.weatherCode !== undefined ? getWeatherCondition(fav.weatherCode, fav.isDay) : null;
          
          return (
            <div
              key={`${fav.lat}_${fav.lon}_${index}`}
              className="favorite-card glass-panel-sub animate-scale-up"
              onClick={() => onSelectFavorite(fav)}
            >
              <button
                type="button"
                className="remove-fav-btn"
                onClick={(e) => {
                  e.stopPropagation(); // prevent selecting the card
                  onRemoveFavorite(fav);
                }}
                title="Remove from Favorites"
              >
                <X size={14} />
              </button>

              <div className="fav-details">
                <MapPin size={12} className="fav-pin-icon" />
                <span className="fav-city-name" title={fav.name}>{fav.name}</span>
                <span className="fav-country-name">{fav.country}</span>
              </div>

              <div className="fav-weather-info">
                {fav.loading ? (
                  <Loader2 className="animate-spin fav-loading-spinner" size={16} />
                ) : fav.temp !== undefined && condition ? (
                  <>
                    <WeatherIcon iconName={condition.iconName} size={20} className="fav-icon" />
                    <span className="fav-temp">{formatTemp(fav.temp, isFahrenheit)}</span>
                  </>
                ) : (
                  <span className="fav-no-data">--</span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
