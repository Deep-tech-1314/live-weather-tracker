from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient, QFont
from src.services.weather_service import get_weather_condition, format_temp
import time

class TemperatureRangeBar(QWidget):
    """
    Apple Weather style relative range bar comparing day min/max with weekly absolute bounds.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.day_min = 0.0
        self.day_max = 0.0
        self.abs_min = -10.0
        self.abs_max = 40.0
        self.setMinimumSize(100, 16)
        self.setMaximumSize(120, 16)
        
    def set_range(self, day_min: float, day_max: float, abs_min: float, abs_max: float):
        self.day_min = day_min
        self.day_max = day_max
        self.abs_min = abs_min
        self.abs_max = abs_max
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        bar_h = 4.0
        cy = (h - bar_h) / 2.0
        
        # 1. Draw background track (representing absolute weekly limits)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(255, 255, 255, 15)))
        painter.drawRoundedRect(QRectF(0, cy, w, bar_h), 2.0, 2.0)
        
        # 2. Draw active range bar
        span = self.abs_max - self.abs_min
        if span <= 0:
            span = 1.0
            
        left_ratio = (self.day_min - self.abs_min) / span
        right_ratio = (self.day_max - self.abs_min) / span
        
        # Clamp ratios between 0.0 and 1.0
        left_ratio = max(0.0, min(left_ratio, 1.0))
        right_ratio = max(0.0, min(right_ratio, 1.0))
        
        rx = left_ratio * w
        rw = (right_ratio - left_ratio) * w
        if rw < bar_h:
            rw = bar_h  # make sure it is visible
            
        # Draw gradient representing temperature color feel (e.g. blue to orange)
        grad = QLinearGradient(rx, 0, rx + rw, 0)
        grad.setColorAt(0.0, QColor('#38bdf8'))  # sky blue
        grad.setColorAt(1.0, QColor('#f59e0b'))  # orange
        
        painter.setBrush(QBrush(grad))
        painter.drawRoundedRect(QRectF(rx, cy, rw, bar_h), 2.0, 2.0)


class DailyRow(QWidget):
    """
    A single day row displaying the day label, icon, min/max, and range bar.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(8, 6, 8, 6)
        self.layout.setSpacing(12)
        
        # Day name
        self.day_lbl = QLabel("Friday", self)
        self.day_lbl.setObjectName("dayName")
        self.day_lbl.setFixedWidth(80)
        self.layout.addWidget(self.day_lbl)
        
        # Icon
        self.icon_lbl = QLabel("☀️", self)
        self.icon_lbl.setObjectName("dayIcon")
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_lbl.setFixedWidth(30)
        self.layout.addWidget(self.icon_lbl)
        
        # Low temp
        self.low_lbl = QLabel("12°", self)
        self.low_lbl.setObjectName("dayLow")
        self.low_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.low_lbl.setFixedWidth(35)
        self.layout.addWidget(self.low_lbl)
        
        # Apple Weather range bar
        self.range_bar = TemperatureRangeBar(self)
        self.layout.addWidget(self.range_bar)
        
        # High temp
        self.high_lbl = QLabel("22°", self)
        self.high_lbl.setObjectName("dayHigh")
        self.high_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.high_lbl.setFixedWidth(35)
        self.layout.addWidget(self.high_lbl)
        
        self.setStyleSheet("""
            QLabel {
                background: transparent;
                border: none;
                font-family: 'Outfit';
                font-size: 13px;
            }
            QLabel#dayName {
                color: white;
                font-weight: 500;
            }
            QLabel#dayIcon {
                font-size: 18px;
            }
            QLabel#dayLow {
                color: #94a3b8;
            }
            QLabel#dayHigh {
                color: white;
                font-weight: bold;
            }
        """)

    def set_data(self, time_str: str, code: int, temp_min: float, temp_max: float, abs_min: float, abs_max: float, is_today: bool, is_fahrenheit: bool):
        # Format Day Name
        try:
            t_struct = time.strptime(time_str, "%Y-%m-%d")
            if is_today:
                self.day_lbl.setText("Today")
            else:
                self.day_lbl.setText(time.strftime("%A", t_struct))
        except Exception:
            self.day_lbl.setText(time_str)
            
        # Format Icon
        cond = get_weather_condition(code, is_day=True)
        self.icon_lbl.setText(cond['icon'])
        
        # Low and High texts
        low_val = format_temp(temp_min, is_fahrenheit).replace('C', '').replace('F', '')
        high_val = format_temp(temp_max, is_fahrenheit).replace('C', '').replace('F', '')
        
        self.low_lbl.setText(low_val)
        self.high_lbl.setText(high_val)
        
        # Set range limits
        self.range_bar.set_range(temp_min, temp_max, abs_min, abs_max)


class DailyForecast(QWidget):
    """
    Vertical block container displaying a list of 10-day forecast rows.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(18, 18, 18, 18)
        self.layout.setSpacing(8)
        
        # Header Label
        self.header_lbl = QLabel("📅  10-DAY FORECAST", self)
        self.header_lbl.setStyleSheet("""
            font-family: 'Outfit';
            font-size: 13px;
            font-weight: 600;
            color: #94a3b8;
            background: transparent;
            border: none;
        """)
        self.layout.addWidget(self.header_lbl)
        
        # Sub-container layout for daily rows
        self.rows_layout = QVBoxLayout()
        self.rows_layout.setSpacing(4)
        self.layout.addLayout(self.rows_layout)
        
        self.setStyleSheet("""
            DailyForecast {
                background: rgba(15, 23, 42, 90);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 20px;
            }
        """)

    def set_data(self, data: dict, is_fahrenheit: bool):
        # Clear rows
        while self.rows_layout.count():
            item = self.rows_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        # Sliced indices: Index 30 is Today. We take 10 indices: 30 to 39
        today_idx = 30
        daily = data['daily']
        
        # Find absolute min and max temperatures across the 10 days to calibrate range bars
        temps_min = daily['temp_min'][today_idx : today_idx + 10]
        temps_max = daily['temp_max'][today_idx : today_idx + 10]
        
        abs_min = min(temps_min)
        abs_max = max(temps_max)
        
        for offset in range(10):
            idx = today_idx + offset
            if idx >= len(daily['time']):
                break
                
            row_widget = DailyRow(self)
            
            t_str = daily['time'][idx]
            code = daily['weather_code'][idx]
            t_min = daily['temp_min'][idx]
            t_max = daily['temp_max'][idx]
            
            is_today = (offset == 0)
            row_widget.set_data(
                time_str=t_str,
                code=code,
                temp_min=t_min,
                temp_max=t_max,
                abs_min=abs_min,
                abs_max=abs_max,
                is_today=is_today,
                is_fahrenheit=is_fahrenheit
            )
            
            self.rows_layout.addWidget(row_widget)
