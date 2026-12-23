import math
from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel, QVBoxLayout, QHBoxLayout, QProgressBar
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF
from src.services.weather_service import format_temp

class WindCompass(QWidget):
    """
    A custom painted compass showing wind direction and speed.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.angle = 0.0  # Wind direction in degrees (0 is North)
        self.speed = 0.0  # Wind speed in km/h
        self.setMinimumSize(80, 80)
        self.setMaximumSize(80, 80)
        
    def set_wind(self, speed: float, angle: float):
        self.speed = speed
        self.angle = angle
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        r = min(w, h) / 2.0 - 5.0
        cx, cy = w / 2.0, h / 2.0
        
        # 1. Draw outer circular dial ring
        painter.setPen(QPen(QColor(255, 255, 255, 25), 1.5))
        painter.setBrush(QBrush(QColor(255, 255, 255, 5)))
        painter.drawEllipse(QPointF(cx, cy), r, r)
        
        # 2. Draw compass points markers (N, E, S, W)
        painter.setPen(QPen(QColor(148, 163, 184, 150)))
        painter.setFont(QFont("Outfit", 8, QFont.Weight.Bold))
        painter.drawText(QRectF(cx - 10, cy - r + 2, 20, 10), Qt.AlignmentFlag.AlignCenter, "N")
        painter.drawText(QRectF(cx - 10, cy + r - 12, 20, 10), Qt.AlignmentFlag.AlignCenter, "S")
        painter.drawText(QRectF(cx - r + 2, cy - 5, 10, 10), Qt.AlignmentFlag.AlignCenter, "W")
        painter.drawText(QRectF(cx + r - 12, cy - 5, 10, 10), Qt.AlignmentFlag.AlignCenter, "E")
        
        # 3. Draw rotating Arrow representing Wind direction
        painter.save()
        painter.translate(cx, cy)
        # Wind direction angle is where wind blows FROM.
        # Rotate by angle + 180 so arrow points in the direction wind blows TO
        painter.rotate(self.angle + 180)
        
        # Draw Arrow polygon pointing UP
        arrow = QPolygonF([
            QPointF(0, -r + 8),      # Tip
            QPointF(6, -r + 18),     # Right bottom
            QPointF(2, -r + 16),     # Inner indent
            QPointF(0, -r + 14),     # Center indent
            QPointF(-2, -r + 16),    # Inner indent
            QPointF(-6, -r + 18)     # Left bottom
        ])
        
        # Solid glow brush
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(56, 189, 248)))  # glowing sky blue
        painter.drawPolygon(arrow)
        painter.restore()
        
        # 4. Draw Center Speed text
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Outfit", 9, QFont.Weight.Bold))
        speed_str = f"{round(self.speed)}"
        painter.drawText(QRectF(cx - 20, cy - 12, 40, 15), Qt.AlignmentFlag.AlignCenter, speed_str)
        
        painter.setPen(QColor(148, 163, 184))
        painter.setFont(QFont("Outfit", 7))
        painter.drawText(QRectF(cx - 20, cy + 2, 40, 10), Qt.AlignmentFlag.AlignCenter, "km/h")


class MetricCard(QWidget):
    """
    Individual glassmorphic metric card.
    """
    def __init__(self, title: str, icon: str, parent=None):
        super().__init__(parent)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(16, 16, 16, 16)
        self.layout.setSpacing(8)
        
        # Title & Icon header
        header = QHBoxLayout()
        self.icon_lbl = QLabel(icon, self)
        self.icon_lbl.setStyleSheet("font-size: 16px; background: transparent; border: none;")
        
        self.title_lbl = QLabel(title, self)
        self.title_lbl.setStyleSheet("font-family: 'Outfit'; font-size: 13px; font-weight: 500; color: #94a3b8; background: transparent; border: none;")
        
        header.addWidget(self.icon_lbl)
        header.addWidget(self.title_lbl)
        header.addStretch()
        self.layout.addLayout(header)
        
        # Sub-container for main metrics
        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(4)
        self.layout.addLayout(self.content_layout)
        
        self.setStyleSheet("""
            MetricCard {
                background: rgba(15, 23, 42, 90);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 16px;
            }
        """)

    def add_widget(self, widget: QWidget):
        self.content_layout.addWidget(widget)


class MetricsGrid(QWidget):
    """
    A 2x3 or 3x2 responsive grid of live weather metrics.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(12)
        
        # Create Cards
        # 1. Wind Card
        self.wind_card = MetricCard("WIND STATUS", "💨", self)
        self.compass = WindCompass(self)
        self.wind_desc = QLabel("NNW • Gentle breeze", self)
        self.wind_desc.setStyleSheet("font-family: 'Outfit'; font-size: 11px; color: #94a3b8;")
        
        wind_inner = QHBoxLayout()
        wind_inner.addWidget(self.compass)
        
        wind_text_layout = QVBoxLayout()
        wind_text_layout.addStretch()
        wind_text_layout.addWidget(self.wind_desc)
        wind_text_layout.addStretch()
        
        wind_inner.addLayout(wind_text_layout)
        wind_inner.addStretch()
        self.wind_card.layout.addLayout(wind_inner)
        
        # 2. Humidity Card
        self.humidity_card = MetricCard("HUMIDITY", "💧", self)
        self.humidity_val = QLabel("64%", self)
        self.humidity_val.setStyleSheet("font-family: 'Outfit'; font-size: 28px; font-weight: bold; color: white;")
        self.humidity_bar = QProgressBar(self)
        self.humidity_bar.setTextVisible(False)
        self.humidity_bar.setFixedHeight(6)
        self.humidity_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(255, 255, 255, 0.08);
                border: none;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background: #38bdf8;
                border-radius: 3px;
            }
        """)
        self.humidity_desc = QLabel("The dew point is 14°C right now.", self)
        self.humidity_desc.setStyleSheet("font-family: 'Outfit'; font-size: 11px; color: #94a3b8;")
        
        self.humidity_card.add_widget(self.humidity_val)
        self.humidity_card.add_widget(self.humidity_bar)
        self.humidity_card.add_widget(self.humidity_desc)
        
        # 3. UV Index Card
        self.uv_card = MetricCard("UV INDEX", "☀️", self)
        self.uv_val = QLabel("4", self)
        self.uv_val.setStyleSheet("font-family: 'Outfit'; font-size: 28px; font-weight: bold; color: white;")
        self.uv_level = QLabel("Moderate", self)
        self.uv_level.setStyleSheet("font-family: 'Outfit'; font-size: 14px; font-weight: 500; color: white;")
        self.uv_bar = QProgressBar(self)
        self.uv_bar.setTextVisible(False)
        self.uv_bar.setFixedHeight(6)
        self.uv_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(255, 255, 255, 0.08);
                border: none;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10b981, stop:0.5 #f59e0b, stop:1 #ef4444);
                border-radius: 3px;
            }
        """)
        
        self.uv_card.add_widget(self.uv_val)
        self.uv_card.add_widget(self.uv_level)
        self.uv_card.add_widget(self.uv_bar)
        
        # 4. Visibility Card
        self.vis_card = MetricCard("VISIBILITY", "👁️", self)
        self.vis_val = QLabel("10 km", self)
        self.vis_val.setStyleSheet("font-family: 'Outfit'; font-size: 28px; font-weight: bold; color: white;")
        self.vis_desc = QLabel("Perfectly clear view.", self)
        self.vis_desc.setStyleSheet("font-family: 'Outfit'; font-size: 11px; color: #94a3b8; margin-top: 10px;")
        
        self.vis_card.add_widget(self.vis_val)
        self.vis_card.add_widget(self.vis_desc)
        
        # 5. Pressure Card
        self.pressure_card = MetricCard("PRESSURE", "⏲️", self)
        self.pressure_val = QLabel("1013 hPa", self)
        self.pressure_val.setStyleSheet("font-family: 'Outfit'; font-size: 28px; font-weight: bold; color: white;")
        self.pressure_desc = QLabel("Standard normal pressure", self)
        self.pressure_desc.setStyleSheet("font-family: 'Outfit'; font-size: 11px; color: #94a3b8; margin-top: 10px;")
        
        self.pressure_card.add_widget(self.pressure_val)
        self.pressure_card.add_widget(self.pressure_desc)
        
        # 6. Precipitation Card
        self.precip_card = MetricCard("PRECIPITATION", "🌧️", self)
        self.precip_val = QLabel("0.0 mm", self)
        self.precip_val.setStyleSheet("font-family: 'Outfit'; font-size: 28px; font-weight: bold; color: white;")
        self.precip_desc = QLabel("No rainfall expected in the next 24h.", self)
        self.precip_desc.setStyleSheet("font-family: 'Outfit'; font-size: 11px; color: #94a3b8; margin-top: 10px;")
        
        self.precip_card.add_widget(self.precip_val)
        self.precip_card.add_widget(self.precip_desc)
        
        # Grid Placement (2 rows, 3 columns)
        self.grid.addWidget(self.wind_card, 0, 0)
        self.grid.addWidget(self.humidity_card, 0, 1)
        self.grid.addWidget(self.uv_card, 0, 2)
        self.grid.addWidget(self.vis_card, 1, 0)
        self.grid.addWidget(self.pressure_card, 1, 1)
        self.grid.addWidget(self.precip_card, 1, 2)

    def set_data(self, data: dict, is_fahrenheit: bool):
        current = data['current']
        
        # 1. Update Wind Card
        speed = current['wind_speed']
        angle = current['wind_direction']
        self.compass.set_wind(speed, angle)
        
        # Describe wind direction
        directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
        idx = int(((angle + 11.25) % 360) / 22.5)
        wind_dir = directions[idx]
        
        # Wind speed categorization (Beaufort scale simple mapping)
        if speed < 5: speed_txt = "Calm"
        elif speed < 12: speed_txt = "Light breeze"
        elif speed < 20: speed_txt = "Gentle breeze"
        elif speed < 30: speed_txt = "Moderate breeze"
        elif speed < 40: speed_txt = "Fresh breeze"
        else: speed_txt = "Strong wind"
        
        self.wind_desc.setText(f"{wind_dir} • {speed_txt}")
        
        # 2. Update Humidity Card
        hum = current['humidity']
        self.humidity_val.setText(f"{hum}%")
        self.humidity_bar.setValue(int(hum))
        
        # Estimate dew point
        t = current['temperature']
        dew_point = t - ((100 - hum) / 5)
        dew_str = format_temp(dew_point, is_fahrenheit)
        self.humidity_desc.setText(f"The dew point is {dew_str} right now.")
        
        # 3. Update UV Index Card
        uv = current['uv_index']
        self.uv_val.setText(f"{round(uv, 1)}")
        
        # Set progress chunk
        self.uv_bar.setValue(int(min(uv / 12.0 * 100.0, 100.0)))
        
        if uv < 3: uv_txt, uv_color = "Low", "#10b981"
        elif uv < 6: uv_txt, uv_color = "Moderate", "#f59e0b"
        elif uv < 8: uv_txt, uv_color = "High", "#ef4444"
        elif uv < 11: uv_txt, uv_color = "Very High", "#ec4899"
        else: uv_txt, uv_color = "Extreme", "#8b5cf6"
        
        self.uv_level.setText(uv_txt)
        self.uv_level.setStyleSheet(f"font-family: 'Outfit'; font-size: 14px; font-weight: bold; color: {uv_color};")
        
        # 4. Update Visibility Card
        # Extract closest hourly visibility
        try:
            current_time = current['time']
            hourly_times = data['hourly']['time']
            
            # Simple list find closest hour index
            import time
            target_struct = time.strptime(current_time, "%Y-%m-%dT%H:%M")
            target_sec = time.mktime(target_struct)
            
            closest_idx = 0
            min_diff = float('inf')
            for i, t_str in enumerate(hourly_times):
                t_struct = time.strptime(t_str, "%Y-%m-%dT%H:%M")
                diff = abs(time.mktime(t_struct) - target_sec)
                if diff < min_diff:
                    min_diff = diff
                    closest_idx = i
            
            visibility_m = data['hourly']['visibility'][closest_idx]
            if visibility_m is not None:
                vis_km = visibility_m / 1000.0
                self.vis_val.setText(f"{round(vis_km, 1)} km")
                if vis_km > 9: self.vis_desc.setText("Perfectly clear view.")
                elif vis_km > 5: self.vis_desc.setText("Standard moderate visibility.")
                else: self.vis_desc.setText("Reduced visibility. Drive carefully.")
            else:
                self.vis_val.setText("10 km")
                self.vis_desc.setText("Clear view.")
        except Exception:
            self.vis_val.setText("10 km")
            self.vis_desc.setText("Clear view.")
            
        # 5. Update Pressure Card
        press = current['pressure']
        self.pressure_val.setText(f"{round(press)} hPa")
        if press > 1020: self.pressure_desc.setText("High pressure. Clear conditions.")
        elif press > 1009: self.pressure_desc.setText("Normal atmospheric pressure.")
        else: self.pressure_desc.setText("Low pressure. Stormy weather possible.")
        
        # 6. Update Precipitation Card
        prec = current['precipitation']
        self.precip_val.setText(f"{prec:.1f} mm")
        
        # Show precipitation probability in daily if available
        today_idx = 30
        daily_precip_sum = data['daily']['precipitation_sum'][today_idx]
        if daily_precip_sum > 0:
            self.precip_desc.setText(f"Daily precipitation total: {daily_precip_sum:.1f} mm.")
        else:
            self.precip_desc.setText("No rainfall expected today.")
