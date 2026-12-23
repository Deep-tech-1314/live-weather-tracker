import React from 'react';

interface MetricCardProps {
  icon: React.ReactNode;
  title: string;
  value: string;
  subtext?: string;
  progress?: number; // 0 to 100 for a micro-progress bar
  progressColor?: string;
  children?: React.ReactNode;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  icon,
  title,
  value,
  subtext,
  progress,
  progressColor = 'rgba(56, 189, 248, 0.8)', // light blue
  children,
}) => {
  return (
    <div className="metric-card glass-panel animate-scale-up">
      <div className="metric-card-header">
        <span className="metric-icon">{icon}</span>
        <span className="metric-title">{title}</span>
      </div>
      <div className="metric-card-body">
        <span className="metric-value">{value}</span>
        {subtext && <span className="metric-subtext">{subtext}</span>}
        
        {progress !== undefined && (
          <div className="metric-progress-wrapper">
            <div className="metric-progress-track">
              <div
                className="metric-progress-bar"
                style={{
                  width: `${Math.min(100, Math.max(0, progress))}%`,
                  backgroundColor: progressColor,
                }}
              />
            </div>
          </div>
        )}
        
        {children}
      </div>
    </div>
  );
};
