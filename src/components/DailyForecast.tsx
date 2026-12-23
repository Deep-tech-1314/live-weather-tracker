import React from 'react';
import { getWeatherCondition, formatTemp } from '../services/weatherService';
import type { WeatherData } from '../services/weatherService';
import { WeatherIcon } from './CurrentWeather';
import { CalendarDays, Droplets, Wind } from 'lucide-react';

interface DailyForecastProps {
  data: WeatherData;
  isFahrenheit: boolean;
}

export const DailyForecast: React.FC<DailyForecastProps> = ({ data, isFahrenheit }) => {
  // Slicing forecast daily data: from index 30 (today) to the end (14 days total)
  const todayIndex = 30;
  
  const slicedDaily = {
    time: data.daily.time.slice(todayIndex, todayIndex + 10), // Show 10 days for optimal UI layout
    weatherCode: data.daily.weatherCode.slice(todayIndex, todayIndex + 10),
    tempMax: data.daily.tempMax.slice(todayIndex, todayIndex + 10),
    tempMin: data.daily.tempMin.slice(todayIndex, todayIndex + 10),
    precipitationSum: data.daily.precipitationSum.slice(todayIndex, todayIndex + 10),
    windSpeedMax: data.daily.windSpeedMax.slice(todayIndex, todayIndex + 10),
  };

  // Find absolute max and min temperatures across the forecast period to calibrate the temperature bars
  const absMin = Math.min(...slicedDaily.tempMin);
  const absMax = Math.max(...slicedDaily.tempMax);
  const tempRange = absMax - absMin || 1;

  const formatDayName = (dateString: string, index: number) => {
    if (index === 0) return 'Today';
    
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString('en-US', { weekday: 'short' });
    } catch (e) {
      return dateString;
    }
  };

  const formatDate = (dateString: string) => {
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    } catch (e) {
      return dateString;
    }
  };

  return (
    <div className="daily-forecast-section glass-panel animate-fade-in">
      <div className="section-title-wrapper">
        <CalendarDays size={18} className="section-icon" />
        <h3 className="section-title">10-Day Extended Forecast</h3>
      </div>

      <div className="daily-forecast-list">
        {slicedDaily.time.map((time, idx) => {
          const maxTemp = slicedDaily.tempMax[idx];
          const minTemp = slicedDaily.tempMin[idx];
          const code = slicedDaily.weatherCode[idx];
          const precip = slicedDaily.precipitationSum[idx];
          const wind = slicedDaily.windSpeedMax[idx];
          const condition = getWeatherCondition(code, true);

          // Calculate percentage coordinates for the visual temperature range bar
          const leftPercent = ((minTemp - absMin) / tempRange) * 100;
          const rightPercent = ((maxTemp - absMin) / tempRange) * 100;
          const barWidth = rightPercent - leftPercent;

          return (
            <div key={time} className="daily-forecast-row animate-slide-right">
              {/* Day & Date info */}
              <div className="daily-row-date">
                <span className="daily-day">{formatDayName(time, idx)}</span>
                <span className="daily-date">{formatDate(time)}</span>
              </div>

              {/* Weather Condition and Icon */}
              <div className="daily-row-condition">
                <WeatherIcon iconName={condition.iconName} size={24} />
                <span className="daily-cond-label">{condition.label}</span>
              </div>

              {/* Precipitation & Wind badges */}
              <div className="daily-row-stats">
                {precip > 0 ? (
                  <div className="daily-stat-badge precip" title="Precipitation">
                    <Droplets size={12} />
                    <span>{precip.toFixed(1)}mm</span>
                  </div>
                ) : (
                  <div className="daily-stat-badge silent" title="No rain expected">
                    <Droplets size={12} />
                    <span>0mm</span>
                  </div>
                )}
                <div className="daily-stat-badge wind" title="Max Wind Speed">
                  <Wind size={12} />
                  <span>{Math.round(wind)}km/h</span>
                </div>
              </div>

              {/* Min Temp Label */}
              <span className="daily-temp-min-label">
                {formatTemp(minTemp, isFahrenheit)}
              </span>

              {/* Premium temperature gauge bar */}
              <div className="daily-temp-bar-container">
                <div className="daily-temp-bar-track">
                  <div
                    className="daily-temp-bar-fill"
                    style={{
                      left: `${leftPercent}%`,
                      width: `${Math.max(8, barWidth)}%`,
                    }}
                  />
                </div>
              </div>

              {/* Max Temp Label */}
              <span className="daily-temp-max-label">
                {formatTemp(maxTemp, isFahrenheit)}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
