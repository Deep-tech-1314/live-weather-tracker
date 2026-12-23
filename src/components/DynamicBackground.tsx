import React, { useEffect, useState } from 'react';
import { getWeatherCondition } from '../services/weatherService';

interface DynamicBackgroundProps {
  weatherCode: number;
  isDay: boolean;
}

export const DynamicBackground: React.FC<DynamicBackgroundProps> = ({ weatherCode, isDay }) => {
  const condition = getWeatherCondition(weatherCode, isDay);
  const [stars, setStars] = useState<{ id: number; cx: number; cy: number; r: number; delay: number }[]>([]);
  const [rainDrops, setRainDrops] = useState<{ id: number; left: number; delay: number; duration: number; length: number }[]>([]);
  const [snowflakes, setSnowflakes] = useState<{ id: number; left: number; delay: number; duration: number; size: number }[]>([]);

  useEffect(() => {
    // Generate twinkling stars for clear night
    if (!isDay && (weatherCode === 0 || weatherCode === 1)) {
      const generatedStars = Array.from({ length: 60 }).map((_, i) => ({
        id: i,
        cx: Math.random() * 100,
        cy: Math.random() * 100,
        r: Math.random() * 0.8 + 0.3,
        delay: Math.random() * 5,
      }));
      setStars(generatedStars);
    } else {
      setStars([]);
    }

    // Generate rain particles
    const isRain = [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99].includes(weatherCode);
    if (isRain) {
      const count = weatherCode === 95 || weatherCode === 82 ? 60 : 30; // heavy rain has more particles
      const generatedRain = Array.from({ length: count }).map((_, i) => ({
        id: i,
        left: Math.random() * 100,
        delay: Math.random() * -2,
        duration: Math.random() * 0.6 + 0.4,
        length: Math.random() * 20 + 10,
      }));
      setRainDrops(generatedRain);
    } else {
      setRainDrops([]);
    }

    // Generate snow particles
    const isSnow = [71, 73, 75, 77, 85, 86].includes(weatherCode);
    if (isSnow) {
      const count = 40;
      const generatedSnow = Array.from({ length: count }).map((_, i) => ({
        id: i,
        left: Math.random() * 100,
        delay: Math.random() * -5,
        duration: Math.random() * 4 + 3,
        size: Math.random() * 3 + 1.5,
      }));
      setSnowflakes(generatedSnow);
    } else {
      setSnowflakes([]);
    }
  }, [weatherCode, isDay]);

  // Render lightning flashes for thunderstorms
  const isThunder = [95, 96, 99].includes(weatherCode);

  return (
    <div
      className="dynamic-bg-container"
      style={{
        background: condition.bgGradient,
        transition: 'background 1.5s ease-in-out',
      }}
    >
      {/* Twilight Glow / Sunrise / Sunset effect */}
      {isDay && weatherCode === 0 && (
        <div className="sun-glow" />
      )}

      {/* Lightning Overlay */}
      {isThunder && <div className="lightning-flash" />}

      {/* Twinkling Stars (Night only) */}
      {!isDay && stars.length > 0 && (
        <svg className="stars-layer" width="100%" height="100%">
          {stars.map((star) => (
            <circle
              key={star.id}
              cx={`${star.cx}%`}
              cy={`${star.cy}%`}
              r={star.r}
              fill="#ffffff"
              style={{
                animation: `twinkle 3s infinite ease-in-out`,
                animationDelay: `${star.delay}s`,
                opacity: 0.3 + Math.random() * 0.7,
              }}
            />
          ))}
        </svg>
      )}

      {/* Drifting Clouds (Cloudy, partly cloudy) */}
      {[1, 2, 3, 45, 48].includes(weatherCode) && (
        <div className="clouds-layer">
          <div className="cloud cloud-1" />
          <div className="cloud cloud-2" />
          <div className="cloud cloud-3" />
        </div>
      )}

      {/* Rain Effect */}
      {rainDrops.length > 0 && (
        <div className="rain-layer">
          {rainDrops.map((drop) => (
            <div
              key={drop.id}
              className="rain-drop"
              style={{
                left: `${drop.left}%`,
                animationDelay: `${drop.delay}s`,
                animationDuration: `${drop.duration}s`,
                height: `${drop.length}px`,
              }}
            />
          ))}
        </div>
      )}

      {/* Snow Effect */}
      {snowflakes.length > 0 && (
        <div className="snow-layer">
          {snowflakes.map((flake) => (
            <div
              key={flake.id}
              className="snowflake"
              style={{
                left: `${flake.left}%`,
                animationDelay: `${flake.delay}s`,
                animationDuration: `${flake.duration}s`,
                width: `${flake.size}px`,
                height: `${flake.size}px`,
              }}
            />
          ))}
        </div>
      )}

      {/* Atmospheric Fog Mist Overlay */}
      {[45, 48].includes(weatherCode) && (
        <div className="fog-mist-layer" />
      )}
    </div>
  );
};
