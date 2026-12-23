import React, { useEffect, useState } from 'react';
import { 
  Sun, Moon, Cloud, CloudSun, CloudMoon, CloudRain, 
  CloudDrizzle, CloudSnow, CloudLightning, CloudFog, 
  Heart, Calendar, Clock, ArrowUp, ArrowDown, HelpCircle 
} from 'lucide-react';
import { getWeatherCondition, formatTemp } from '../services/weatherService';
import type { WeatherData } from '../services/weatherService';

interface CurrentWeatherProps {
  data: WeatherData;
  cityName: string;
  country: string;
  isFahrenheit: boolean;
  onToggleUnit: () => void;
  isFavorite: boolean;
  onToggleFavorite: () => void;
}

// Helper component to dynamically select Lucide weather icon
export const WeatherIcon: React.FC<{ iconName: string; size?: number; className?: string }> = ({
  iconName,
  size = 64,
  className = '',
}) => {
  switch (iconName) {
    case 'Sun':
      return <Sun size={size} className={`icon-sunny ${className}`} />;
    case 'Moon':
      return <Moon size={size} className={`icon-moon ${className}`} />;
    case 'Cloud':
      return <Cloud size={size} className={`icon-cloudy ${className}`} />;
    case 'CloudSun':
      return <CloudSun size={size} className={`icon-partly-cloudy ${className}`} />;
    case 'CloudMoon':
      return <CloudMoon size={size} className={`icon-partly-cloudy-night ${className}`} />;
    case 'CloudRain':
      return <CloudRain size={size} className={`icon-rainy ${className}`} />;
    case 'CloudDrizzle':
      return <CloudDrizzle size={size} className={`icon-drizzle ${className}`} />;
    case 'CloudSnow':
      return <CloudSnow size={size} className={`icon-snowy ${className}`} />;
    case 'CloudLightning':
      return <CloudLightning size={size} className={`icon-thunderstorm ${className}`} />;
    case 'CloudFog':
      return <CloudFog size={size} className={`icon-foggy ${className}`} />;
    default:
      return <HelpCircle size={size} className={className} />;
  }
};

export const CurrentWeather: React.FC<CurrentWeatherProps> = ({
  data,
  cityName,
  country,
  isFahrenheit,
  onToggleUnit,
  isFavorite,
  onToggleFavorite,
}) => {
  const current = data.current;
  const condition = getWeatherCondition(current.weatherCode, current.isDay);
  const [localTime, setLocalTime] = useState('');

  // Find today's daily forecast index
  // The daily array contains 44 items: indices 0-29 are past, 30 is today, 31-43 are future
  const todayIndex = 30; 
  const todayMax = data.daily.tempMax[todayIndex];
  const todayMin = data.daily.tempMin[todayIndex];

  useEffect(() => {
    // Format timezone-specific local time
    const updateTime = () => {
      try {
        const date = new Date();
        const formatter = new Intl.DateTimeFormat('en-US', {
          timeZone: data.timezone,
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
          hour12: true,
        });
        setLocalTime(formatter.format(date));
      } catch (e) {
        setLocalTime(new Date().toLocaleTimeString());
      }
    };

    updateTime();
    const interval = setInterval(updateTime, 1000);
    return () => clearInterval(interval);
  }, [data.timezone]);

  const formattedDate = new Date(current.time).toLocaleDateString('en-US', {
    weekday: 'long',
    month: 'short',
    day: 'numeric',
  });

  return (
    <div className="current-weather-card glass-panel main-weather-glow animate-fade-in">
      <div className="current-weather-header">
        <div className="location-info">
          <h2 className="city-title">{cityName}</h2>
          <p className="country-subtitle">{country}</p>
        </div>
        
        <div className="header-controls">
          {/* Temperature unit switch */}
          <button 
            type="button" 
            className="unit-toggle-btn glass-btn" 
            onClick={onToggleUnit}
            title={isFahrenheit ? 'Switch to Celsius' : 'Switch to Fahrenheit'}
          >
            °{isFahrenheit ? 'C' : 'F'}
          </button>

          {/* Favorites heart button */}
          <button
            type="button"
            className={`favorite-toggle-btn glass-btn ${isFavorite ? 'active' : ''}`}
            onClick={onToggleFavorite}
            title={isFavorite ? 'Remove from Favorites' : 'Add to Favorites'}
          >
            <Heart size={20} fill={isFavorite ? '#ff4757' : 'none'} stroke={isFavorite ? '#ff4757' : 'currentColor'} />
          </button>
        </div>
      </div>

      <div className="current-weather-display">
        <div className="weather-main-details">
          <h1 className="current-temp animate-pulse-slow">
            {formatTemp(current.temperature, isFahrenheit)}
          </h1>
          <div className="condition-wrapper">
            <span className="condition-label">{condition.label}</span>
            <span className="feels-like-label">
              Feels like {formatTemp(current.apparentTemperature, isFahrenheit)}
            </span>
          </div>
        </div>

        <div className="weather-condition-art">
          <WeatherIcon iconName={condition.iconName} size={110} className="floating-animation" />
        </div>
      </div>

      <div className="current-weather-footer">
        <div className="footer-meta-item">
          <Calendar size={16} />
          <span>{formattedDate}</span>
        </div>
        <div className="footer-meta-item">
          <Clock size={16} />
          <span>{localTime}</span>
        </div>
        <div className="footer-meta-item temp-extremes">
          <span className="temp-extreme-high">
            <ArrowUp size={14} />
            {formatTemp(todayMax, isFahrenheit)}
          </span>
          <span className="temp-extreme-low">
            <ArrowDown size={14} />
            {formatTemp(todayMin, isFahrenheit)}
          </span>
        </div>
      </div>
    </div>
  );
};
