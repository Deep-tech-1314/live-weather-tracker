import React from 'react';
import { getWeatherCondition, formatTemp } from '../services/weatherService';
import type { WeatherData } from '../services/weatherService';
import { WeatherIcon } from './CurrentWeather';
import { CalendarRange, Droplets } from 'lucide-react';

interface HourlyForecastProps {
  data: WeatherData;
  isFahrenheit: boolean;
}

export const HourlyForecast: React.FC<HourlyForecastProps> = ({ data, isFahrenheit }) => {
  // Find current hour index in the hourly array
  const currentHourTime = data.current.time.slice(0, 13) + ':00'; // e.g. "2026-05-22T00:00"
  let startIndex = data.hourly.time.findIndex(t => t.startsWith(currentHourTime));
  
  if (startIndex === -1) {
    // Fallback if exact match not found
    startIndex = 30 * 24; // approximately start of today (30 days of history * 24 hours)
  }

  // Take the next 24 hours
  const hourlySlice = {
    time: data.hourly.time.slice(startIndex, startIndex + 24),
    temperature: data.hourly.temperature.slice(startIndex, startIndex + 24),
    weatherCode: data.hourly.weatherCode.slice(startIndex, startIndex + 24),
    precipitationProbability: data.hourly.precipitationProbability.slice(startIndex, startIndex + 24),
  };

  const formatHour = (isoString: string) => {
    try {
      const date = new Date(isoString);
      return date.toLocaleTimeString('en-US', {
        hour: 'numeric',
        hour12: true,
      });
    } catch (e) {
      return isoString.split('T')[1]?.slice(0, 5) || isoString;
    }
  };

  return (
    <div className="hourly-forecast-section glass-panel animate-fade-in">
      <div className="section-title-wrapper">
        <CalendarRange size={18} className="section-icon" />
        <h3 className="section-title">Hourly Forecast (Next 24h)</h3>
      </div>
      <div className="hourly-cards-container custom-scrollbar-x">
        {hourlySlice.time.map((time, idx) => {
          const temp = hourlySlice.temperature[idx];
          const code = hourlySlice.weatherCode[idx];
          const rainProb = hourlySlice.precipitationProbability[idx];
          const condition = getWeatherCondition(code, true); // use day mode for forecasts
          const isCurrentHour = idx === 0;

          return (
            <div
              key={time}
              className={`hourly-card glass-panel-sub ${isCurrentHour ? 'current-hour-card' : ''}`}
            >
              <span className="hourly-time">{isCurrentHour ? 'Now' : formatHour(time)}</span>
              <div className="hourly-icon-wrapper">
                <WeatherIcon iconName={condition.iconName} size={28} />
              </div>
              <span className="hourly-temp">{formatTemp(temp, isFahrenheit)}</span>
              <div className="hourly-precipitation">
                <Droplets size={12} className="precip-icon" />
                <span className="precip-text">{rainProb}%</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
