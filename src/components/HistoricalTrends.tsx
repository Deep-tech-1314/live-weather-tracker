import React, { useState, useMemo, useRef } from 'react';
import { formatTemp } from '../services/weatherService';
import type { WeatherData } from '../services/weatherService';
import { History, Thermometer, CloudRain, Wind } from 'lucide-react';

interface HistoricalTrendsProps {
  data: WeatherData;
  isFahrenheit: boolean;
}

type MetricType = 'temp' | 'precip' | 'wind';
type RangeType = 7 | 14 | 30;

export const HistoricalTrends: React.FC<HistoricalTrendsProps> = ({ data, isFahrenheit }) => {
  const [metric, setMetric] = useState<MetricType>('temp');
  const [rangeDays, setRangeDays] = useState<RangeType>(7);
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);
  const [tooltipPos, setTooltipPos] = useState<{ x: number; y: number } | null>(null);
  
  const containerRef = useRef<HTMLDivElement>(null);

  // Exclude current day and future forecast (indices 0 to 29 are the past 30 days of daily history)
  const historyData = useMemo(() => {
    const totalHistory = 30;
    const startIndex = totalHistory - rangeDays; // e.g. 30 - 7 = 23 (indices 23 to 29)
    
    return {
      time: data.daily.time.slice(startIndex, totalHistory),
      weatherCode: data.daily.weatherCode.slice(startIndex, totalHistory),
      tempMax: data.daily.tempMax.slice(startIndex, totalHistory),
      tempMin: data.daily.tempMin.slice(startIndex, totalHistory),
      precipitationSum: data.daily.precipitationSum.slice(startIndex, totalHistory),
      windSpeedMax: data.daily.windSpeedMax.slice(startIndex, totalHistory),
    };
  }, [data, rangeDays]);

  // Chart coordinate calculations
  const chartWidth = 560;
  const chartHeight = 220;
  const paddingX = 40;
  const paddingY = 30;

  const points = useMemo(() => {
    const n = historyData.time.length;
    if (n === 0) return [];

    let minVal = 0;
    let maxVal = 100;

    if (metric === 'temp') {
      const allTemps = [...historyData.tempMin, ...historyData.tempMax];
      minVal = Math.min(...allTemps) - 2;
      maxVal = Math.max(...allTemps) + 2;
    } else if (metric === 'precip') {
      minVal = 0;
      maxVal = Math.max(...historyData.precipitationSum, 1) + 1;
    } else {
      minVal = 0;
      maxVal = Math.max(...historyData.windSpeedMax, 10) + 5;
    }

    const valRange = maxVal - minVal || 1;
    const getX = (i: number) => paddingX + (i * (chartWidth - 2 * paddingX)) / (n - 1 || 1);
    const getY = (val: number) => chartHeight - paddingY - ((val - minVal) / valRange) * (chartHeight - 2 * paddingY);

    return historyData.time.map((time, i) => {
      const date = new Date(time);
      const label = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });

      if (metric === 'temp') {
        const maxValRaw = historyData.tempMax[i];
        const minValRaw = historyData.tempMin[i];
        
        return {
          x: getX(i),
          yMax: getY(maxValRaw),
          yMin: getY(minValRaw),
          valMax: maxValRaw,
          valMin: minValRaw,
          label,
        };
      } else if (metric === 'precip') {
        const valRaw = historyData.precipitationSum[i];
        return {
          x: getX(i),
          y: getY(valRaw),
          val: valRaw,
          label,
        };
      } else {
        const valRaw = historyData.windSpeedMax[i];
        return {
          x: getX(i),
          y: getY(valRaw),
          val: valRaw,
          label,
        };
      }
    });
  }, [historyData, metric, rangeDays]);

  // Construct SVG paths
  const paths = useMemo(() => {
    if (points.length === 0) return { lineMax: '', lineMin: '', lineSingle: '', areaMax: '', areaMin: '', areaSingle: '' };

    if (metric === 'temp') {
      const maxCoords = points.map(p => `${p.x},${p.yMax}`);
      const minCoords = points.map(p => `${p.x},${p.yMin}`);
      
      const lineMax = `M ${maxCoords.join(' L ')}`;
      const lineMin = `M ${minCoords.join(' L ')}`;

      // Area fills
      const areaMax = `${lineMax} L ${points[points.length - 1].x},${chartHeight - paddingY} L ${points[0].x},${chartHeight - paddingY} Z`;
      const areaMin = `${lineMin} L ${points[points.length - 1].x},${chartHeight - paddingY} L ${points[0].x},${chartHeight - paddingY} Z`;

      return { lineMax, lineMin, areaMax, areaMin };
    } else {
      const coords = points.map(p => `${p.x},${p.y}`);
      const lineSingle = `M ${coords.join(' L ')}`;
      const areaSingle = `${lineSingle} L ${points[points.length - 1].x},${chartHeight - paddingY} L ${points[0].x},${chartHeight - paddingY} Z`;

      return { lineSingle, areaSingle };
    }
  }, [points, metric]);

  const handleMouseMove = (e: React.MouseEvent<SVGRectElement>, idx: number) => {
    setHoveredIdx(idx);
    
    if (containerRef.current) {
      const rect = containerRef.current.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top - 80;
      setTooltipPos({ x, y });
    }
  };

  const handleMouseLeave = () => {
    setHoveredIdx(null);
    setTooltipPos(null);
  };

  const currentHoveredPoint = hoveredIdx !== null ? points[hoveredIdx] : null;

  return (
    <div ref={containerRef} className="historical-trends-section glass-panel animate-scale-up">
      <div className="historical-trends-header">
        <div className="section-title-wrapper">
          <History size={18} className="section-icon" />
          <h3 className="section-title">Historical Trends</h3>
        </div>

        {/* Controls */}
        <div className="historical-controls">
          {/* Metric select */}
          <div className="metric-select-group">
            <button
              type="button"
              className={`metric-select-btn ${metric === 'temp' ? 'active' : ''}`}
              onClick={() => { setMetric('temp'); handleMouseLeave(); }}
              title="Temperature Trends"
            >
              <Thermometer size={14} />
              <span>Temp</span>
            </button>
            <button
              type="button"
              className={`metric-select-btn ${metric === 'precip' ? 'active' : ''}`}
              onClick={() => { setMetric('precip'); handleMouseLeave(); }}
              title="Rainfall Trends"
            >
              <CloudRain size={14} />
              <span>Rain</span>
            </button>
            <button
              type="button"
              className={`metric-select-btn ${metric === 'wind' ? 'active' : ''}`}
              onClick={() => { setMetric('wind'); handleMouseLeave(); }}
              title="Wind Trends"
            >
              <Wind size={14} />
              <span>Wind</span>
            </button>
          </div>

          {/* Time range select */}
          <div className="range-select-group">
            {([7, 14, 30] as RangeType[]).map((r) => (
              <button
                key={r}
                type="button"
                className={`range-select-btn ${rangeDays === r ? 'active' : ''}`}
                onClick={() => { setRangeDays(r); handleMouseLeave(); }}
              >
                {r}D
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* SVG Canvas wrapper */}
      <div className="chart-canvas-wrapper">
        <svg
          viewBox={`0 0 ${chartWidth} ${chartHeight}`}
          className="historical-chart-svg"
          onMouseLeave={handleMouseLeave}
        >
          {/* Gradients */}
          <defs>
            <linearGradient id="tempMaxGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#ff7675" stopOpacity="0.4" />
              <stop offset="100%" stopColor="#ff7675" stopOpacity="0.0" />
            </linearGradient>
            <linearGradient id="tempMinGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#74b9ff" stopOpacity="0.3" />
              <stop offset="100%" stopColor="#74b9ff" stopOpacity="0.0" />
            </linearGradient>
            <linearGradient id="precipGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#0984e3" stopOpacity="0.4" />
              <stop offset="100%" stopColor="#0984e3" stopOpacity="0.0" />
            </linearGradient>
            <linearGradient id="windGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#00cec9" stopOpacity="0.4" />
              <stop offset="100%" stopColor="#00cec9" stopOpacity="0.0" />
            </linearGradient>
          </defs>

          {/* Grid lines (horizontal) */}
          <line x1={paddingX} y1={paddingY} x2={chartWidth - paddingX} y2={paddingY} className="chart-grid-line" />
          <line x1={paddingX} y1={(chartHeight) / 2} x2={chartWidth - paddingX} y2={(chartHeight) / 2} className="chart-grid-line" />
          <line x1={paddingX} y1={chartHeight - paddingY} x2={chartWidth - paddingX} y2={chartHeight - paddingY} className="chart-grid-line" />

          {/* Draw chart items */}
          {metric === 'temp' ? (
            <>
              {/* Min Temp Area */}
              <path d={paths.areaMin} fill="url(#tempMinGrad)" className="chart-area-path" />
              {/* Max Temp Area */}
              <path d={paths.areaMax} fill="url(#tempMaxGrad)" className="chart-area-path" />
              
              {/* Min Temp Line */}
              <path d={paths.lineMin} fill="none" stroke="#74b9ff" strokeWidth="2.5" className="chart-line-path" />
              {/* Max Temp Line */}
              <path d={paths.lineMax} fill="none" stroke="#ff7675" strokeWidth="2.5" className="chart-line-path" />
            </>
          ) : (
            <>
              {/* Single Metric Area */}
              <path d={paths.areaSingle} fill={metric === 'precip' ? 'url(#precipGrad)' : 'url(#windGrad)'} className="chart-area-path" />
              {/* Single Metric Line */}
              <path
                d={paths.lineSingle}
                fill="none"
                stroke={metric === 'precip' ? '#0984e3' : '#00cec9'}
                strokeWidth="2.5"
                className="chart-line-path"
              />
            </>
          )}

          {/* Interactive circles / hover grids */}
          {points.map((p: any, idx) => {
            const isHovered = hoveredIdx === idx;
            
            return (
              <g key={idx}>
                {/* Vertical hover marker line */}
                {isHovered && (
                  <line
                    x1={p.x}
                    y1={paddingY}
                    x2={p.x}
                    y2={chartHeight - paddingY}
                    stroke="rgba(255, 255, 255, 0.2)"
                    strokeDasharray="4 4"
                    strokeWidth="1.5"
                  />
                )}

                {/* Data Points */}
                {metric === 'temp' ? (
                  <>
                    <circle
                      cx={p.x}
                      cy={p.yMax}
                      r={isHovered ? 6 : 4}
                      fill="#ff7675"
                      className="chart-dot"
                    />
                    <circle
                      cx={p.x}
                      cy={p.yMin}
                      r={isHovered ? 6 : 4}
                      fill="#74b9ff"
                      className="chart-dot"
                    />
                  </>
                ) : (
                  <circle
                    cx={p.x}
                    cy={p.y}
                    r={isHovered ? 6 : 4}
                    fill={metric === 'precip' ? '#0984e3' : '#00cec9'}
                    className="chart-dot"
                  />
                )}

                {/* Invisible hover intercept bar */}
                <rect
                  x={p.x - (chartWidth - 2 * paddingX) / (points.length * 2)}
                  y={paddingY}
                  width={(chartWidth - 2 * paddingX) / points.length}
                  height={chartHeight - 2 * paddingY}
                  fill="transparent"
                  style={{ cursor: 'pointer' }}
                  onMouseMove={(e) => handleMouseMove(e, idx)}
                />
              </g>
            );
          })}

          {/* Axis Labels (X Axis only, evenly spaced dates) */}
          {points.map((p, idx) => {
            // Render labels for sparse days to prevent overlap (every N days depending on total count)
            const showLabel = 
              rangeDays === 7 || 
              (rangeDays === 14 && idx % 2 === 0) || 
              (rangeDays === 30 && idx % 5 === 0) || 
              idx === points.length - 1;

            if (!showLabel) return null;

            return (
              <text
                key={idx}
                x={p.x}
                y={chartHeight - 10}
                textAnchor="middle"
                className="chart-axis-label"
              >
                {p.label}
              </text>
            );
          })}
        </svg>

        {/* HTML Tooltip overlay */}
        {tooltipPos && currentHoveredPoint && (
          <div
            className="chart-tooltip glass-panel-sub animate-fade-in"
            style={{
              position: 'absolute',
              left: `${tooltipPos.x}px`,
              top: `${tooltipPos.y}px`,
              pointerEvents: 'none',
              transform: 'translateX(-50%)',
            }}
          >
            <div className="tooltip-date">{currentHoveredPoint.label}</div>
            <div className="tooltip-metrics">
              {metric === 'temp' ? (
                <>
                  <div className="tooltip-row temp-high">
                    <span className="dot" />
                    <span className="lbl">High:</span>
                    <span className="val">
                      {formatTemp((currentHoveredPoint as any).valMax, isFahrenheit)}
                    </span>
                  </div>
                  <div className="tooltip-row temp-low">
                    <span className="dot" />
                    <span className="lbl">Low:</span>
                    <span className="val">
                      {formatTemp((currentHoveredPoint as any).valMin, isFahrenheit)}
                    </span>
                  </div>
                </>
              ) : metric === 'precip' ? (
                <div className="tooltip-row rain">
                  <span className="dot" />
                  <span className="lbl">Rain:</span>
                  <span className="val">{(currentHoveredPoint as any).val.toFixed(1)} mm</span>
                </div>
              ) : (
                <div className="tooltip-row wind">
                  <span className="dot" />
                  <span className="lbl">Wind:</span>
                  <span className="val">{Math.round((currentHoveredPoint as any).val)} km/h</span>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
